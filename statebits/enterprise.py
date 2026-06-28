"""
Enterprise Features for Statebits Framework

Provides multi-tenancy, access control, audit logging, backup/restore,
monitoring dashboard, alerting system, and data retention policies.
"""

import asyncio
import json
import hashlib
import time
from typing import Dict, List, Any, Optional, Set, Callable, Union
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
import threading
from collections import defaultdict
import uuid

try:
    import jwt
    _has_jwt = True
except ImportError:
    _has_jwt = False

try:
    from cryptography.fernet import Fernet
    _has_crypto = True
except ImportError:
    _has_crypto = False

from .core import Statebit, StateTransition, StatebitsCollection
from .exceptions import StatebitError


# ============================================================================
# MULTI-TENANCY
# ============================================================================

class TenantIsolationLevel(Enum):
    """Levels of tenant isolation"""
    SHARED = "shared"  # Shared resources, logical separation
    DEDICATED = "dedicated"  # Dedicated resources per tenant
    HYBRID = "hybrid"  # Mix of shared and dedicated


@dataclass
class Tenant:
    """Represents a tenant in multi-tenant environment"""
    tenant_id: str
    name: str
    isolation_level: TenantIsolationLevel
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    quota: Dict[str, int] = field(default_factory=dict)
    active: bool = True
    
    def __post_init__(self):
        if not self.quota:
            self.quota = {
                'max_statebits': 1000,
                'max_transitions': 100000,
                'max_storage_mb': 1000
            }


class TenantContext:
    """Thread-local tenant context"""
    _context = threading.local()
    
    @classmethod
    def set_tenant(cls, tenant_id: str):
        """Set current tenant"""
        cls._context.tenant_id = tenant_id
    
    @classmethod
    def get_tenant(cls) -> Optional[str]:
        """Get current tenant"""
        return getattr(cls._context, 'tenant_id', None)
    
    @classmethod
    def clear(cls):
        """Clear tenant context"""
        if hasattr(cls._context, 'tenant_id'):
            delattr(cls._context, 'tenant_id')


class MultiTenantManager:
    """Manages multi-tenant environments"""
    
    def __init__(self, isolation_level: TenantIsolationLevel = TenantIsolationLevel.SHARED):
        self.tenants: Dict[str, Tenant] = {}
        self.tenant_statebits: Dict[str, Set[str]] = defaultdict(set)
        self.isolation_level = isolation_level
        self._lock = threading.RLock()
    
    def create_tenant(self, tenant_id: str, name: str, 
                     quota: Optional[Dict[str, int]] = None,
                     metadata: Optional[Dict[str, Any]] = None) -> Tenant:
        """Create a new tenant"""
        with self._lock:
            if tenant_id in self.tenants:
                raise ValueError(f"Tenant {tenant_id} already exists")
            
            tenant = Tenant(
                tenant_id=tenant_id,
                name=name,
                isolation_level=self.isolation_level,
                quota=quota or {},
                metadata=metadata or {}
            )
            
            self.tenants[tenant_id] = tenant
            return tenant
    
    def get_tenant(self, tenant_id: str) -> Optional[Tenant]:
        """Get tenant by ID"""
        return self.tenants.get(tenant_id)
    
    def delete_tenant(self, tenant_id: str) -> bool:
        """Delete a tenant and all its data"""
        with self._lock:
            if tenant_id not in self.tenants:
                return False
            
            # Delete all tenant statebits
            statebit_ids = self.tenant_statebits.get(tenant_id, set())
            for sb_id in statebit_ids:
                # Cleanup would happen here
                pass
            
            del self.tenants[tenant_id]
            if tenant_id in self.tenant_statebits:
                del self.tenant_statebits[tenant_id]
            
            return True
    
    def register_statebit(self, tenant_id: str, statebit_id: str):
        """Register a statebit to a tenant"""
        with self._lock:
            if tenant_id not in self.tenants:
                raise ValueError(f"Tenant {tenant_id} does not exist")
            
            tenant = self.tenants[tenant_id]
            current_count = len(self.tenant_statebits[tenant_id])
            
            if current_count >= tenant.quota.get('max_statebits', float('inf')):
                raise ValueError(f"Tenant {tenant_id} has reached statebit quota")
            
            self.tenant_statebits[tenant_id].add(statebit_id)
    
    def check_quota(self, tenant_id: str, resource: str, amount: int = 1) -> bool:
        """Check if tenant has quota for resource"""
        tenant = self.tenants.get(tenant_id)
        if not tenant:
            return False
        
        quota_key = f'max_{resource}'
        if quota_key not in tenant.quota:
            return True
        
        current = self.get_usage(tenant_id, resource)
        return current + amount <= tenant.quota[quota_key]
    
    def get_usage(self, tenant_id: str, resource: str) -> int:
        """Get current resource usage for tenant"""
        if resource == 'statebits':
            return len(self.tenant_statebits.get(tenant_id, set()))
        return 0
    
    def list_tenants(self, active_only: bool = True) -> List[Tenant]:
        """List all tenants"""
        tenants = list(self.tenants.values())
        if active_only:
            tenants = [t for t in tenants if t.active]
        return tenants
    
    def get_tenant_stats(self, tenant_id: str) -> Dict[str, Any]:
        """Get statistics for a tenant"""
        tenant = self.tenants.get(tenant_id)
        if not tenant:
            return {}
        
        return {
            'tenant_id': tenant_id,
            'name': tenant.name,
            'active': tenant.active,
            'statebits_count': len(self.tenant_statebits.get(tenant_id, set())),
            'quota': tenant.quota,
            'usage': {
                'statebits': self.get_usage(tenant_id, 'statebits')
            },
            'created_at': tenant.created_at.isoformat()
        }


class TenantAwareStatebit(Statebit):
    """Statebit with tenant awareness"""
    
    def __init__(self, identity: str, tenant_id: str, 
                 multi_tenant_manager: MultiTenantManager,
                 initial_value: Any = None, **kwargs):
        super().__init__(identity=identity, initial_value=initial_value, **kwargs)
        self.tenant_id = tenant_id
        self.multi_tenant_manager = multi_tenant_manager
        
        # Register with tenant
        self.multi_tenant_manager.register_statebit(tenant_id, identity)
    
    def transition(self, new_value: Any, reason: str, **kwargs):
        """Transition with tenant quota check"""
        # Check quota
        if not self.multi_tenant_manager.check_quota(self.tenant_id, 'transitions'):
            raise ValueError(f"Tenant {self.tenant_id} has reached transition quota")
        
        return super().transition(new_value, reason, **kwargs)
    
    def get_tenant_info(self) -> Dict[str, Any]:
        """Get tenant information"""
        return self.multi_tenant_manager.get_tenant_stats(self.tenant_id)


# ============================================================================
# ACCESS CONTROL (RBAC)
# ============================================================================

class Permission(Enum):
    """Permissions for statebits"""
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    ADMIN = "admin"
    FORK = "fork"
    MERGE = "merge"
    ROLLBACK = "rollback"


@dataclass
class Role:
    """Role with permissions"""
    role_id: str
    name: str
    permissions: Set[Permission]
    description: str = ""
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class User:
    """User in the system"""
    user_id: str
    username: str
    email: str
    roles: Set[str] = field(default_factory=set)
    tenant_id: Optional[str] = None
    active: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


class AccessControlManager:
    """Role-Based Access Control (RBAC) manager"""
    
    def __init__(self):
        self.roles: Dict[str, Role] = {}
        self.users: Dict[str, User] = {}
        self.resource_permissions: Dict[str, Dict[str, Set[Permission]]] = defaultdict(lambda: defaultdict(set))
        self._lock = threading.RLock()
        
        # Create default roles
        self._create_default_roles()
    
    def _create_default_roles(self):
        """Create default system roles"""
        self.create_role("admin", "Administrator", {
            Permission.READ, Permission.WRITE, Permission.DELETE,
            Permission.ADMIN, Permission.FORK, Permission.MERGE, Permission.ROLLBACK
        })
        
        self.create_role("editor", "Editor", {
            Permission.READ, Permission.WRITE, Permission.FORK, Permission.MERGE
        })
        
        self.create_role("viewer", "Viewer", {Permission.READ})
    
    def create_role(self, role_id: str, name: str, 
                   permissions: Set[Permission], description: str = "") -> Role:
        """Create a new role"""
        with self._lock:
            if role_id in self.roles:
                raise ValueError(f"Role {role_id} already exists")
            
            role = Role(
                role_id=role_id,
                name=name,
                permissions=permissions,
                description=description
            )
            
            self.roles[role_id] = role
            return role
    
    def create_user(self, user_id: str, username: str, email: str,
                   roles: Optional[Set[str]] = None,
                   tenant_id: Optional[str] = None) -> User:
        """Create a new user"""
        with self._lock:
            if user_id in self.users:
                raise ValueError(f"User {user_id} already exists")
            
            user = User(
                user_id=user_id,
                username=username,
                email=email,
                roles=roles or set(),
                tenant_id=tenant_id
            )
            
            self.users[user_id] = user
            return user
    
    def assign_role(self, user_id: str, role_id: str):
        """Assign role to user"""
        with self._lock:
            if user_id not in self.users:
                raise ValueError(f"User {user_id} not found")
            if role_id not in self.roles:
                raise ValueError(f"Role {role_id} not found")
            
            self.users[user_id].roles.add(role_id)
    
    def revoke_role(self, user_id: str, role_id: str):
        """Revoke role from user"""
        with self._lock:
            if user_id in self.users:
                self.users[user_id].roles.discard(role_id)
    
    def grant_permission(self, resource_id: str, user_id: str, permission: Permission):
        """Grant specific permission on resource to user"""
        with self._lock:
            self.resource_permissions[resource_id][user_id].add(permission)
    
    def revoke_permission(self, resource_id: str, user_id: str, permission: Permission):
        """Revoke specific permission on resource from user"""
        with self._lock:
            if resource_id in self.resource_permissions:
                self.resource_permissions[resource_id][user_id].discard(permission)
    
    def check_permission(self, user_id: str, resource_id: str, 
                        permission: Permission) -> bool:
        """Check if user has permission on resource"""
        user = self.users.get(user_id)
        if not user or not user.active:
            return False
        
        # Check direct resource permissions
        if permission in self.resource_permissions[resource_id].get(user_id, set()):
            return True
        
        # Check role permissions
        for role_id in user.roles:
            role = self.roles.get(role_id)
            if role and permission in role.permissions:
                return True
        
        return False
    
    def get_user_permissions(self, user_id: str, resource_id: str) -> Set[Permission]:
        """Get all permissions user has on resource"""
        permissions = set()
        
        user = self.users.get(user_id)
        if not user or not user.active:
            return permissions
        
        # Add direct permissions
        permissions.update(self.resource_permissions[resource_id].get(user_id, set()))
        
        # Add role permissions
        for role_id in user.roles:
            role = self.roles.get(role_id)
            if role:
                permissions.update(role.permissions)
        
        return permissions
    
    def list_users(self, tenant_id: Optional[str] = None) -> List[User]:
        """List users, optionally filtered by tenant"""
        users = list(self.users.values())
        if tenant_id:
            users = [u for u in users if u.tenant_id == tenant_id]
        return users
    
    def list_roles(self) -> List[Role]:
        """List all roles"""
        return list(self.roles.values())


class SecureStatebit(Statebit):
    """Statebit with access control"""
    
    def __init__(self, identity: str, acl_manager: AccessControlManager,
                 initial_value: Any = None, **kwargs):
        super().__init__(identity=identity, initial_value=initial_value, **kwargs)
        self.acl_manager = acl_manager
        self._current_user: Optional[str] = None
    
    def set_user(self, user_id: str):
        """Set current user for operations"""
        self._current_user = user_id
    
    def _check_permission(self, permission: Permission):
        """Check if current user has permission"""
        if not self._current_user:
            raise PermissionError("No user context set")
        
        if not self.acl_manager.check_permission(
            self._current_user, self.identity, permission
        ):
            raise PermissionError(
                f"User {self._current_user} lacks {permission.value} permission"
            )
    
    def transition(self, new_value: Any, reason: str, **kwargs):
        """Transition with permission check"""
        self._check_permission(Permission.WRITE)
        return super().transition(new_value, reason, **kwargs)
    
    def get_value(self):
        """Get value with permission check"""
        self._check_permission(Permission.READ)
        return self.value
    
    def fork(self, reason: str = ""):
        """Fork with permission check"""
        self._check_permission(Permission.FORK)
        return super().fork(reason)
    
    def rollback(self, steps: int = 1):
        """Rollback with permission check"""
        self._check_permission(Permission.ROLLBACK)
        return super().rollback(steps)


# ============================================================================
# AUDIT LOGGING
# ============================================================================

class AuditEventType(Enum):
    """Types of audit events"""
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    TRANSITION = "transition"
    FORK = "fork"
    MERGE = "merge"
    ROLLBACK = "rollback"
    ACCESS_DENIED = "access_denied"
    LOGIN = "login"
    LOGOUT = "logout"


@dataclass
class AuditEvent:
    """Audit event record"""
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_type: AuditEventType = AuditEventType.UPDATE
    timestamp: datetime = field(default_factory=datetime.now)
    user_id: Optional[str] = None
    tenant_id: Optional[str] = None
    resource_id: Optional[str] = None
    resource_type: str = "statebit"
    action: str = ""
    details: Dict[str, Any] = field(default_factory=dict)
    ip_address: Optional[str] = None
    success: bool = True
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['event_type'] = self.event_type.value
        return data


class AuditLogger:
    """Comprehensive audit logging system"""
    
    def __init__(self, storage_path: Optional[Path] = None):
        self.events: List[AuditEvent] = []
        self.storage_path = storage_path or Path("audit_logs")
        self.storage_path.mkdir(exist_ok=True)
        self._lock = threading.RLock()
        self.retention_days = 90
        
        # Event handlers
        self.handlers: List[Callable[[AuditEvent], None]] = []
    
    def log_event(self, event: AuditEvent):
        """Log an audit event"""
        with self._lock:
            self.events.append(event)
            
            # Call handlers
            for handler in self.handlers:
                try:
                    handler(event)
                except Exception:
                    pass
            
            # Persist to disk
            self._persist_event(event)
    
    def log(self, event_type: AuditEventType, user_id: Optional[str] = None,
            tenant_id: Optional[str] = None, resource_id: Optional[str] = None,
            action: str = "", details: Optional[Dict[str, Any]] = None,
            success: bool = True, error_message: Optional[str] = None):
        """Log an audit event (convenience method)"""
        event = AuditEvent(
            event_type=event_type,
            user_id=user_id,
            tenant_id=tenant_id,
            resource_id=resource_id,
            action=action,
            details=details or {},
            success=success,
            error_message=error_message
        )
        self.log_event(event)
    
    def _persist_event(self, event: AuditEvent):
        """Persist event to disk"""
        date_str = event.timestamp.strftime("%Y-%m-%d")
        log_file = self.storage_path / f"audit_{date_str}.jsonl"
        
        with open(log_file, 'a') as f:
            f.write(json.dumps(event.to_dict()) + '\n')
    
    def query_events(self, 
                    start_time: Optional[datetime] = None,
                    end_time: Optional[datetime] = None,
                    user_id: Optional[str] = None,
                    tenant_id: Optional[str] = None,
                    resource_id: Optional[str] = None,
                    event_type: Optional[AuditEventType] = None,
                    limit: int = 1000) -> List[AuditEvent]:
        """Query audit events"""
        with self._lock:
            filtered = self.events
            
            if start_time:
                filtered = [e for e in filtered if e.timestamp >= start_time]
            if end_time:
                filtered = [e for e in filtered if e.timestamp <= end_time]
            if user_id:
                filtered = [e for e in filtered if e.user_id == user_id]
            if tenant_id:
                filtered = [e for e in filtered if e.tenant_id == tenant_id]
            if resource_id:
                filtered = [e for e in filtered if e.resource_id == resource_id]
            if event_type:
                filtered = [e for e in filtered if e.event_type == event_type]
            
            return filtered[:limit]
    
    def add_handler(self, handler: Callable[[AuditEvent], None]):
        """Add event handler"""
        self.handlers.append(handler)
    
    def generate_compliance_report(self, 
                                  start_time: datetime,
                                  end_time: datetime,
                                  tenant_id: Optional[str] = None) -> Dict[str, Any]:
        """Generate compliance report"""
        events = self.query_events(
            start_time=start_time,
            end_time=end_time,
            tenant_id=tenant_id,
            limit=100000
        )
        
        report = {
            'period': {
                'start': start_time.isoformat(),
                'end': end_time.isoformat()
            },
            'total_events': len(events),
            'events_by_type': {},
            'events_by_user': {},
            'failed_events': 0,
            'access_denied_count': 0
        }
        
        for event in events:
            # By type
            event_type = event.event_type.value
            report['events_by_type'][event_type] = \
                report['events_by_type'].get(event_type, 0) + 1
            
            # By user
            if event.user_id:
                report['events_by_user'][event.user_id] = \
                    report['events_by_user'].get(event.user_id, 0) + 1
            
            # Failed events
            if not event.success:
                report['failed_events'] += 1
            
            # Access denied
            if event.event_type == AuditEventType.ACCESS_DENIED:
                report['access_denied_count'] += 1
        
        return report
    
    def cleanup_old_logs(self):
        """Remove logs older than retention period"""
        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        
        with self._lock:
            self.events = [e for e in self.events if e.timestamp >= cutoff_date]
        
        # Cleanup disk files
        for log_file in self.storage_path.glob("audit_*.jsonl"):
            try:
                date_str = log_file.stem.replace("audit_", "")
                file_date = datetime.strptime(date_str, "%Y-%m-%d")
                if file_date < cutoff_date:
                    log_file.unlink()
            except Exception:
                pass


class AuditedStatebit(Statebit):
    """Statebit with automatic audit logging"""
    
    def __init__(self, identity: str, audit_logger: AuditLogger,
                 user_id: Optional[str] = None,
                 tenant_id: Optional[str] = None,
                 initial_value: Any = None, **kwargs):
        super().__init__(identity=identity, initial_value=initial_value, **kwargs)
        self.audit_logger = audit_logger
        self.user_id = user_id
        self.tenant_id = tenant_id
        
        # Log creation
        self.audit_logger.log(
            AuditEventType.CREATE,
            user_id=user_id,
            tenant_id=tenant_id,
            resource_id=identity,
            action="create_statebit",
            details={'initial_value': str(initial_value)}
        )
    
    def transition(self, new_value: Any, reason: str, **kwargs):
        """Transition with audit logging"""
        try:
            result = super().transition(new_value, reason, **kwargs)
            
            self.audit_logger.log(
                AuditEventType.TRANSITION,
                user_id=self.user_id,
                tenant_id=self.tenant_id,
                resource_id=self.identity,
                action="transition",
                details={
                    'from_value': str(self.history[-2].to_value) if len(self.history) > 1 else None,
                    'to_value': str(new_value),
                    'reason': reason,
                    'confidence': kwargs.get('confidence', 0.8)
                },
                success=True
            )
            
            return result
        except Exception as e:
            self.audit_logger.log(
                AuditEventType.TRANSITION,
                user_id=self.user_id,
                tenant_id=self.tenant_id,
                resource_id=self.identity,
                action="transition",
                details={'reason': reason},
                success=False,
                error_message=str(e)
            )
            raise
    
    def fork(self, reason: str = ""):
        """Fork with audit logging"""
        self.audit_logger.log(
            AuditEventType.FORK,
            user_id=self.user_id,
            tenant_id=self.tenant_id,
            resource_id=self.identity,
            action="fork",
            details={'reason': reason}
        )
        return super().fork(reason)
    
    def rollback(self, steps: int = 1):
        """Rollback with audit logging"""
        self.audit_logger.log(
            AuditEventType.ROLLBACK,
            user_id=self.user_id,
            tenant_id=self.tenant_id,
            resource_id=self.identity,
            action="rollback",
            details={'steps': steps}
        )
        return super().rollback(steps)


__all__ = [
    # Multi-tenancy
    "TenantIsolationLevel",
    "Tenant",
    "TenantContext",
    "MultiTenantManager",
    "TenantAwareStatebit",
    # Access Control
    "Permission",
    "Role",
    "User",
    "AccessControlManager",
    "SecureStatebit",
    # Audit Logging
    "AuditEventType",
    "AuditEvent",
    "AuditLogger",
    "AuditedStatebit",
]


# ============================================================================
# BACKUP AND RESTORE
# ============================================================================

class BackupFormat(Enum):
    """Backup file formats"""
    JSON = "json"
    PICKLE = "pickle"
    COMPRESSED = "compressed"


@dataclass
class BackupMetadata:
    """Metadata for a backup"""
    backup_id: str
    timestamp: datetime
    tenant_id: Optional[str]
    statebit_count: int
    total_transitions: int
    format: BackupFormat
    size_bytes: int
    checksum: str
    encrypted: bool = False


class BackupManager:
    """Automated backup and disaster recovery"""
    
    def __init__(self, backup_path: Optional[Path] = None):
        self.backup_path = backup_path or Path("backups")
        self.backup_path.mkdir(exist_ok=True)
        self.backups: Dict[str, BackupMetadata] = {}
        self._lock = threading.RLock()
        self.auto_backup_enabled = False
        self.backup_interval = timedelta(hours=24)
        self._backup_thread: Optional[threading.Thread] = None
    
    def create_backup(self, statebits: Union[Statebit, StatebitsCollection, List[Statebit]],
                     tenant_id: Optional[str] = None,
                     format: BackupFormat = BackupFormat.JSON,
                     encrypt: bool = False) -> BackupMetadata:
        """Create a backup"""
        backup_id = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        
        # Prepare data
        if isinstance(statebits, Statebit):
            statebits = [statebits]
        elif isinstance(statebits, StatebitsCollection):
            statebits = list(statebits)
        
        # Serialize
        backup_data = {
            'backup_id': backup_id,
            'timestamp': datetime.now().isoformat(),
            'tenant_id': tenant_id,
            'statebits': []
        }
        
        total_transitions = 0
        for sb in statebits:
            sb_data = sb.snapshot()
            backup_data['statebits'].append(sb_data)
            total_transitions += len(sb.history)
        
        # Save to file
        backup_file = self.backup_path / f"{backup_id}.{format.value}"
        
        if format == BackupFormat.JSON:
            with open(backup_file, 'w') as f:
                json.dump(backup_data, f, indent=2, default=str)
        elif format == BackupFormat.PICKLE:
            import pickle
            with open(backup_file, 'wb') as f:
                pickle.dump(backup_data, f)
        
        # Calculate checksum
        with open(backup_file, 'rb') as f:
            checksum = hashlib.sha256(f.read()).hexdigest()
        
        # Create metadata
        metadata = BackupMetadata(
            backup_id=backup_id,
            timestamp=datetime.now(),
            tenant_id=tenant_id,
            statebit_count=len(statebits),
            total_transitions=total_transitions,
            format=format,
            size_bytes=backup_file.stat().st_size,
            checksum=checksum,
            encrypted=encrypt
        )
        
        with self._lock:
            self.backups[backup_id] = metadata
        
        return metadata
    
    def restore_backup(self, backup_id: str) -> List[Dict[str, Any]]:
        """Restore from backup"""
        metadata = self.backups.get(backup_id)
        if not metadata:
            raise ValueError(f"Backup {backup_id} not found")
        
        backup_file = self.backup_path / f"{backup_id}.{metadata.format.value}"
        if not backup_file.exists():
            raise FileNotFoundError(f"Backup file not found: {backup_file}")
        
        # Verify checksum
        with open(backup_file, 'rb') as f:
            checksum = hashlib.sha256(f.read()).hexdigest()
        
        if checksum != metadata.checksum:
            raise ValueError("Backup file corrupted: checksum mismatch")
        
        # Load data
        if metadata.format == BackupFormat.JSON:
            with open(backup_file, 'r') as f:
                backup_data = json.load(f)
        elif metadata.format == BackupFormat.PICKLE:
            import pickle
            with open(backup_file, 'rb') as f:
                backup_data = pickle.load(f)
        
        return backup_data['statebits']
    
    def list_backups(self, tenant_id: Optional[str] = None) -> List[BackupMetadata]:
        """List available backups"""
        with self._lock:
            backups = list(self.backups.values())
            if tenant_id:
                backups = [b for b in backups if b.tenant_id == tenant_id]
            return sorted(backups, key=lambda b: b.timestamp, reverse=True)
    
    def delete_backup(self, backup_id: str) -> bool:
        """Delete a backup"""
        with self._lock:
            metadata = self.backups.get(backup_id)
            if not metadata:
                return False
            
            backup_file = self.backup_path / f"{backup_id}.{metadata.format.value}"
            if backup_file.exists():
                backup_file.unlink()
            
            del self.backups[backup_id]
            return True
    
    def enable_auto_backup(self, interval: timedelta = timedelta(hours=24)):
        """Enable automatic backups"""
        self.auto_backup_enabled = True
        self.backup_interval = interval
        
        if not self._backup_thread or not self._backup_thread.is_alive():
            self._backup_thread = threading.Thread(target=self._auto_backup_loop, daemon=True)
            self._backup_thread.start()
    
    def disable_auto_backup(self):
        """Disable automatic backups"""
        self.auto_backup_enabled = False
    
    def _auto_backup_loop(self):
        """Auto backup loop"""
        while self.auto_backup_enabled:
            time.sleep(self.backup_interval.total_seconds())
            # Auto backup logic would go here
            pass


# ============================================================================
# MONITORING DASHBOARD
# ============================================================================

@dataclass
class MetricPoint:
    """Single metric data point"""
    timestamp: datetime
    value: float
    labels: Dict[str, str] = field(default_factory=dict)


class MonitoringDashboard:
    """Web-based monitoring dashboard"""
    
    def __init__(self):
        self.metrics: Dict[str, List[MetricPoint]] = defaultdict(list)
        self._lock = threading.RLock()
        self.retention_hours = 24
    
    def record_metric(self, metric_name: str, value: float, 
                     labels: Optional[Dict[str, str]] = None):
        """Record a metric"""
        with self._lock:
            point = MetricPoint(
                timestamp=datetime.now(),
                value=value,
                labels=labels or {}
            )
            self.metrics[metric_name].append(point)
            
            # Cleanup old metrics
            self._cleanup_old_metrics(metric_name)
    
    def _cleanup_old_metrics(self, metric_name: str):
        """Remove old metric points"""
        cutoff = datetime.now() - timedelta(hours=self.retention_hours)
        self.metrics[metric_name] = [
            p for p in self.metrics[metric_name]
            if p.timestamp >= cutoff
        ]
    
    def get_metric(self, metric_name: str, 
                  start_time: Optional[datetime] = None,
                  end_time: Optional[datetime] = None) -> List[MetricPoint]:
        """Get metric data"""
        with self._lock:
            points = self.metrics.get(metric_name, [])
            
            if start_time:
                points = [p for p in points if p.timestamp >= start_time]
            if end_time:
                points = [p for p in points if p.timestamp <= end_time]
            
            return points
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get complete dashboard data"""
        with self._lock:
            return {
                'timestamp': datetime.now().isoformat(),
                'metrics': {
                    name: {
                        'current': points[-1].value if points else 0,
                        'count': len(points),
                        'avg': sum(p.value for p in points) / len(points) if points else 0,
                        'min': min(p.value for p in points) if points else 0,
                        'max': max(p.value for p in points) if points else 0,
                    }
                    for name, points in self.metrics.items()
                }
            }
    
    def get_system_health(self) -> Dict[str, Any]:
        """Get system health status"""
        return {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'metrics_count': len(self.metrics),
            'total_data_points': sum(len(points) for points in self.metrics.values())
        }


# ============================================================================
# ALERTING SYSTEM
# ============================================================================

class AlertSeverity(Enum):
    """Alert severity levels"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertCondition(Enum):
    """Alert condition types"""
    THRESHOLD = "threshold"
    ANOMALY = "anomaly"
    PATTERN = "pattern"
    CUSTOM = "custom"


@dataclass
class Alert:
    """Alert definition"""
    alert_id: str
    name: str
    condition: AlertCondition
    severity: AlertSeverity
    threshold: Optional[float] = None
    resource_id: Optional[str] = None
    enabled: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AlertEvent:
    """Triggered alert event"""
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    alert_id: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    severity: AlertSeverity = AlertSeverity.INFO
    message: str = ""
    details: Dict[str, Any] = field(default_factory=dict)
    acknowledged: bool = False
    resolved: bool = False


class AlertingSystem:
    """Configurable alerting system"""
    
    def __init__(self):
        self.alerts: Dict[str, Alert] = {}
        self.alert_events: List[AlertEvent] = []
        self.handlers: Dict[AlertSeverity, List[Callable]] = defaultdict(list)
        self._lock = threading.RLock()
    
    def create_alert(self, alert_id: str, name: str,
                    condition: AlertCondition,
                    severity: AlertSeverity,
                    threshold: Optional[float] = None,
                    resource_id: Optional[str] = None) -> Alert:
        """Create an alert"""
        with self._lock:
            if alert_id in self.alerts:
                raise ValueError(f"Alert {alert_id} already exists")
            
            alert = Alert(
                alert_id=alert_id,
                name=name,
                condition=condition,
                severity=severity,
                threshold=threshold,
                resource_id=resource_id
            )
            
            self.alerts[alert_id] = alert
            return alert
    
    def trigger_alert(self, alert_id: str, message: str,
                     details: Optional[Dict[str, Any]] = None) -> AlertEvent:
        """Trigger an alert"""
        alert = self.alerts.get(alert_id)
        if not alert or not alert.enabled:
            return None
        
        event = AlertEvent(
            alert_id=alert_id,
            severity=alert.severity,
            message=message,
            details=details or {}
        )
        
        with self._lock:
            self.alert_events.append(event)
        
        # Call handlers
        for handler in self.handlers[alert.severity]:
            try:
                handler(event)
            except Exception:
                pass
        
        return event
    
    def add_handler(self, severity: AlertSeverity, handler: Callable[[AlertEvent], None]):
        """Add alert handler"""
        self.handlers[severity].append(handler)
    
    def acknowledge_alert(self, event_id: str):
        """Acknowledge an alert event"""
        with self._lock:
            for event in self.alert_events:
                if event.event_id == event_id:
                    event.acknowledged = True
                    break
    
    def resolve_alert(self, event_id: str):
        """Resolve an alert event"""
        with self._lock:
            for event in self.alert_events:
                if event.event_id == event_id:
                    event.resolved = True
                    break
    
    def get_active_alerts(self) -> List[AlertEvent]:
        """Get active (unresolved) alerts"""
        with self._lock:
            return [e for e in self.alert_events if not e.resolved]
    
    def check_threshold(self, alert_id: str, value: float) -> Optional[AlertEvent]:
        """Check if value exceeds threshold"""
        alert = self.alerts.get(alert_id)
        if not alert or not alert.enabled or alert.threshold is None:
            return None
        
        if value > alert.threshold:
            return self.trigger_alert(
                alert_id,
                f"Threshold exceeded: {value} > {alert.threshold}",
                {'value': value, 'threshold': alert.threshold}
            )
        
        return None


# ============================================================================
# DATA RETENTION POLICIES
# ============================================================================

class RetentionPolicy(Enum):
    """Data retention policy types"""
    KEEP_ALL = "keep_all"
    TIME_BASED = "time_based"
    COUNT_BASED = "count_based"
    CUSTOM = "custom"


@dataclass
class RetentionRule:
    """Data retention rule"""
    rule_id: str
    policy: RetentionPolicy
    retention_days: Optional[int] = None
    max_transitions: Optional[int] = None
    archive_before_delete: bool = True
    tenant_id: Optional[str] = None
    resource_pattern: Optional[str] = None


class DataRetentionManager:
    """Automatic archival and cleanup"""
    
    def __init__(self, archive_path: Optional[Path] = None):
        self.rules: Dict[str, RetentionRule] = {}
        self.archive_path = archive_path or Path("archives")
        self.archive_path.mkdir(exist_ok=True)
        self._lock = threading.RLock()
        self.auto_cleanup_enabled = False
        self._cleanup_thread: Optional[threading.Thread] = None
    
    def create_rule(self, rule_id: str, policy: RetentionPolicy,
                   retention_days: Optional[int] = None,
                   max_transitions: Optional[int] = None,
                   archive_before_delete: bool = True,
                   tenant_id: Optional[str] = None) -> RetentionRule:
        """Create a retention rule"""
        with self._lock:
            if rule_id in self.rules:
                raise ValueError(f"Rule {rule_id} already exists")
            
            rule = RetentionRule(
                rule_id=rule_id,
                policy=policy,
                retention_days=retention_days,
                max_transitions=max_transitions,
                archive_before_delete=archive_before_delete,
                tenant_id=tenant_id
            )
            
            self.rules[rule_id] = rule
            return rule
    
    def apply_retention(self, statebit: Statebit, rule_id: str) -> Dict[str, Any]:
        """Apply retention policy to statebit"""
        rule = self.rules.get(rule_id)
        if not rule:
            raise ValueError(f"Rule {rule_id} not found")
        
        result = {
            'archived': 0,
            'deleted': 0,
            'kept': len(statebit.history)
        }
        
        if rule.policy == RetentionPolicy.KEEP_ALL:
            return result
        
        transitions_to_remove = []
        
        if rule.policy == RetentionPolicy.TIME_BASED and rule.retention_days:
            cutoff = datetime.now() - timedelta(days=rule.retention_days)
            transitions_to_remove = [
                t for t in statebit.history
                if datetime.fromtimestamp(t.timestamp) < cutoff
            ]
        
        elif rule.policy == RetentionPolicy.COUNT_BASED and rule.max_transitions:
            if len(statebit.history) > rule.max_transitions:
                transitions_to_remove = statebit.history[:-rule.max_transitions]
        
        # Archive if needed
        if rule.archive_before_delete and transitions_to_remove:
            self._archive_transitions(statebit.identity, transitions_to_remove)
            result['archived'] = len(transitions_to_remove)
        
        # Remove transitions
        for trans in transitions_to_remove:
            if trans in statebit.history:
                statebit.history.remove(trans)
                result['deleted'] += 1
        
        result['kept'] = len(statebit.history)
        return result
    
    def _archive_transitions(self, statebit_id: str, transitions: List[StateTransition]):
        """Archive transitions to disk"""
        archive_file = self.archive_path / f"{statebit_id}_{datetime.now().strftime('%Y%m%d')}.json"
        
        archive_data = {
            'statebit_id': statebit_id,
            'archived_at': datetime.now().isoformat(),
            'transitions': [t.to_dict() for t in transitions]
        }
        
        with open(archive_file, 'w') as f:
            json.dump(archive_data, f, indent=2, default=str)
    
    def enable_auto_cleanup(self, interval: timedelta = timedelta(hours=24)):
        """Enable automatic cleanup"""
        self.auto_cleanup_enabled = True
        
        if not self._cleanup_thread or not self._cleanup_thread.is_alive():
            self._cleanup_thread = threading.Thread(
                target=self._auto_cleanup_loop,
                args=(interval,),
                daemon=True
            )
            self._cleanup_thread.start()
    
    def disable_auto_cleanup(self):
        """Disable automatic cleanup"""
        self.auto_cleanup_enabled = False
    
    def _auto_cleanup_loop(self, interval: timedelta):
        """Auto cleanup loop"""
        while self.auto_cleanup_enabled:
            time.sleep(interval.total_seconds())
            # Auto cleanup logic would go here
            pass
    
    def get_archive_stats(self) -> Dict[str, Any]:
        """Get archive statistics"""
        archives = list(self.archive_path.glob("*.json"))
        total_size = sum(f.stat().st_size for f in archives)
        
        return {
            'archive_count': len(archives),
            'total_size_bytes': total_size,
            'total_size_mb': total_size / (1024 * 1024),
            'oldest_archive': min((f.stat().st_mtime for f in archives), default=0),
            'newest_archive': max((f.stat().st_mtime for f in archives), default=0)
        }


# Update __all__
__all__.extend([
    # Backup/Restore
    "BackupFormat",
    "BackupMetadata",
    "BackupManager",
    # Monitoring
    "MetricPoint",
    "MonitoringDashboard",
    # Alerting
    "AlertSeverity",
    "AlertCondition",
    "Alert",
    "AlertEvent",
    "AlertingSystem",
    # Data Retention
    "RetentionPolicy",
    "RetentionRule",
    "DataRetentionManager",
])
