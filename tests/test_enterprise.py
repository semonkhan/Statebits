"""
Tests for Enterprise Features
"""

import pytest
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
import shutil

from statebits import Statebit


def test_enterprise_imports():
    """Test that enterprise module can be imported"""
    try:
        from statebits.enterprise import (
            MultiTenantManager,
            AccessControlManager,
            AuditLogger,
            BackupManager,
            MonitoringDashboard,
            AlertingSystem,
            DataRetentionManager,
        )
        assert True
    except ImportError as e:
        pytest.skip(f"Enterprise features not available: {e}")


def test_multi_tenant_manager():
    """Test multi-tenant manager"""
    from statebits.enterprise import MultiTenantManager, TenantIsolationLevel
    
    manager = MultiTenantManager(isolation_level=TenantIsolationLevel.SHARED)
    
    # Create tenant
    tenant = manager.create_tenant("tenant1", "Test Tenant", quota={'max_statebits': 10})
    assert tenant.tenant_id == "tenant1"
    assert tenant.name == "Test Tenant"
    assert tenant.active
    
    # Get tenant
    retrieved = manager.get_tenant("tenant1")
    assert retrieved.tenant_id == "tenant1"
    
    # List tenants
    tenants = manager.list_tenants()
    assert len(tenants) == 1
    
    # Get stats
    stats = manager.get_tenant_stats("tenant1")
    assert stats['tenant_id'] == "tenant1"
    assert stats['statebits_count'] == 0


def test_tenant_aware_statebit():
    """Test tenant-aware statebit"""
    from statebits.enterprise import MultiTenantManager, TenantAwareStatebit
    
    manager = MultiTenantManager()
    manager.create_tenant("tenant1", "Test Tenant")
    
    # Create tenant-aware statebit
    sb = TenantAwareStatebit(
        identity="test_sb",
        tenant_id="tenant1",
        multi_tenant_manager=manager,
        initial_value=0
    )
    
    assert sb.tenant_id == "tenant1"
    
    # Make transition
    sb.transition(1, "Test transition", confidence=0.9)
    assert sb.value == 1
    
    # Get tenant info
    info = sb.get_tenant_info()
    assert info['tenant_id'] == "tenant1"


def test_access_control_manager():
    """Test access control manager"""
    from statebits.enterprise import AccessControlManager, Permission
    
    acl = AccessControlManager()
    
    # Create user
    user = acl.create_user("user1", "testuser", "test@example.com")
    assert user.user_id == "user1"
    assert user.username == "testuser"
    
    # Assign role
    acl.assign_role("user1", "viewer")
    assert "viewer" in user.roles
    
    # Check permission
    has_read = acl.check_permission("user1", "resource1", Permission.READ)
    assert has_read  # viewer role has READ permission
    
    has_write = acl.check_permission("user1", "resource1", Permission.WRITE)
    assert not has_write  # viewer role doesn't have WRITE permission
    
    # Grant specific permission
    acl.grant_permission("resource1", "user1", Permission.WRITE)
    has_write = acl.check_permission("user1", "resource1", Permission.WRITE)
    assert has_write


def test_secure_statebit():
    """Test secure statebit with access control"""
    from statebits.enterprise import AccessControlManager, SecureStatebit, Permission
    
    acl = AccessControlManager()
    acl.create_user("user1", "testuser", "test@example.com", roles={"editor"})
    
    # Create secure statebit
    sb = SecureStatebit(identity="secure_sb", acl_manager=acl, initial_value=0)
    sb.set_user("user1")
    
    # Should be able to read (editor has READ)
    value = sb.get_value()
    assert value == 0
    
    # Should be able to write (editor has WRITE)
    sb.transition(1, "Test transition", confidence=0.9)
    assert sb.value == 1


def test_audit_logger():
    """Test audit logger"""
    from statebits.enterprise import AuditLogger, AuditEventType
    
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_logger = AuditLogger(storage_path=Path(tmpdir))
        
        # Log event
        audit_logger.log(
            AuditEventType.CREATE,
            user_id="user1",
            tenant_id="tenant1",
            resource_id="resource1",
            action="create_statebit",
            details={'value': 'test'}
        )
        
        # Query events
        events = audit_logger.query_events(user_id="user1")
        assert len(events) == 1
        assert events[0].user_id == "user1"
        assert events[0].event_type == AuditEventType.CREATE
        
        # Generate compliance report
        report = audit_logger.generate_compliance_report(
            start_time=datetime.now() - timedelta(hours=1),
            end_time=datetime.now() + timedelta(hours=1)
        )
        assert report['total_events'] == 1


def test_audited_statebit():
    """Test audited statebit"""
    from statebits.enterprise import AuditLogger, AuditedStatebit, AuditEventType
    
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_logger = AuditLogger(storage_path=Path(tmpdir))
        
        # Create audited statebit
        sb = AuditedStatebit(
            identity="audited_sb",
            audit_logger=audit_logger,
            user_id="user1",
            tenant_id="tenant1",
            initial_value=0
        )
        
        # Make transition (should be logged)
        sb.transition(1, "Test transition", confidence=0.9)
        
        # Check audit log
        events = audit_logger.query_events(resource_id="audited_sb")
        assert len(events) >= 2  # CREATE + TRANSITION
        
        transition_events = [e for e in events if e.event_type == AuditEventType.TRANSITION]
        assert len(transition_events) == 1


def test_backup_manager():
    """Test backup manager"""
    from statebits.enterprise import BackupManager, BackupFormat
    
    with tempfile.TemporaryDirectory() as tmpdir:
        backup_mgr = BackupManager(backup_path=Path(tmpdir))
        
        # Create statebit
        sb = Statebit(identity="test_sb", initial_value=0)
        sb.transition(1, "Test 1", confidence=0.9)
        sb.transition(2, "Test 2", confidence=0.9)
        
        # Create backup
        metadata = backup_mgr.create_backup(sb, tenant_id="tenant1", format=BackupFormat.JSON)
        assert metadata.statebit_count == 1
        assert metadata.total_transitions == 3  # initial + 2 transitions
        assert metadata.tenant_id == "tenant1"
        
        # List backups
        backups = backup_mgr.list_backups()
        assert len(backups) == 1
        
        # Restore backup
        restored_data = backup_mgr.restore_backup(metadata.backup_id)
        assert len(restored_data) == 1


def test_monitoring_dashboard():
    """Test monitoring dashboard"""
    from statebits.enterprise import MonitoringDashboard
    
    dashboard = MonitoringDashboard()
    
    # Record metrics
    dashboard.record_metric("cpu_usage", 0.5, labels={'host': 'server1'})
    dashboard.record_metric("cpu_usage", 0.6, labels={'host': 'server1'})
    dashboard.record_metric("memory_usage", 0.7, labels={'host': 'server1'})
    
    # Get metric
    cpu_metrics = dashboard.get_metric("cpu_usage")
    assert len(cpu_metrics) == 2
    
    # Get dashboard data
    data = dashboard.get_dashboard_data()
    assert 'cpu_usage' in data['metrics']
    assert 'memory_usage' in data['metrics']
    
    # Get system health
    health = dashboard.get_system_health()
    assert health['status'] == 'healthy'


def test_alerting_system():
    """Test alerting system"""
    from statebits.enterprise import AlertingSystem, AlertCondition, AlertSeverity
    
    alerting = AlertingSystem()
    
    # Create alert
    alert = alerting.create_alert(
        alert_id="high_cpu",
        name="High CPU Usage",
        condition=AlertCondition.THRESHOLD,
        severity=AlertSeverity.WARNING,
        threshold=0.8
    )
    assert alert.alert_id == "high_cpu"
    
    # Trigger alert
    event = alerting.trigger_alert("high_cpu", "CPU usage exceeded threshold")
    assert event is not None
    assert event.severity == AlertSeverity.WARNING
    
    # Get active alerts
    active = alerting.get_active_alerts()
    assert len(active) == 1
    
    # Acknowledge alert
    alerting.acknowledge_alert(event.event_id)
    assert event.acknowledged
    
    # Resolve alert
    alerting.resolve_alert(event.event_id)
    assert event.resolved


def test_alert_handlers():
    """Test alert handlers"""
    from statebits.enterprise import AlertingSystem, AlertCondition, AlertSeverity
    
    alerting = AlertingSystem()
    
    # Track handler calls
    handler_called = []
    
    def test_handler(event):
        handler_called.append(event.alert_id)
    
    # Add handler
    alerting.add_handler(AlertSeverity.WARNING, test_handler)
    
    # Create and trigger alert
    alerting.create_alert(
        "test_alert",
        "Test Alert",
        AlertCondition.THRESHOLD,
        AlertSeverity.WARNING
    )
    alerting.trigger_alert("test_alert", "Test message")
    
    assert len(handler_called) == 1
    assert handler_called[0] == "test_alert"


def test_data_retention_manager():
    """Test data retention manager"""
    from statebits.enterprise import DataRetentionManager, RetentionPolicy
    
    with tempfile.TemporaryDirectory() as tmpdir:
        retention_mgr = DataRetentionManager(archive_path=Path(tmpdir))
        
        # Create retention rule
        rule = retention_mgr.create_rule(
            rule_id="keep_recent",
            policy=RetentionPolicy.COUNT_BASED,
            max_transitions=5,
            archive_before_delete=True
        )
        assert rule.rule_id == "keep_recent"
        
        # Create statebit with many transitions
        sb = Statebit(identity="test_sb", initial_value=0)
        for i in range(10):
            sb.transition(i, f"Transition {i}", confidence=0.9)
        
        assert len(sb.history) == 11  # initial + 10 transitions
        
        # Apply retention
        result = retention_mgr.apply_retention(sb, "keep_recent")
        assert result['deleted'] > 0
        assert result['archived'] > 0
        assert len(sb.history) <= 5


def test_time_based_retention():
    """Test time-based retention policy"""
    from statebits.enterprise import DataRetentionManager, RetentionPolicy
    
    with tempfile.TemporaryDirectory() as tmpdir:
        retention_mgr = DataRetentionManager(archive_path=Path(tmpdir))
        
        # Create time-based rule
        rule = retention_mgr.create_rule(
            rule_id="keep_30_days",
            policy=RetentionPolicy.TIME_BASED,
            retention_days=30,
            archive_before_delete=False
        )
        
        # Create statebit
        sb = Statebit(identity="test_sb", initial_value=0)
        sb.transition(1, "Recent", confidence=0.9)
        
        # Apply retention (should keep all since they're recent)
        result = retention_mgr.apply_retention(sb, "keep_30_days")
        assert result['deleted'] == 0


def test_combined_enterprise_features():
    """Test multiple enterprise features together"""
    from statebits.enterprise import (
        MultiTenantManager,
        AccessControlManager,
        AuditLogger,
        TenantAwareStatebit,
        Permission
    )
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Setup
        tenant_mgr = MultiTenantManager()
        acl = AccessControlManager()
        audit_logger = AuditLogger(storage_path=Path(tmpdir))
        
        # Create tenant
        tenant_mgr.create_tenant("tenant1", "Test Tenant")
        
        # Create user with role
        acl.create_user("user1", "testuser", "test@example.com", roles={"editor"})
        
        # Create tenant-aware statebit
        sb = TenantAwareStatebit(
            identity="enterprise_sb",
            tenant_id="tenant1",
            multi_tenant_manager=tenant_mgr,
            initial_value=0
        )
        
        # Make transition
        sb.transition(1, "Test transition", confidence=0.9)
        
        # Verify tenant stats
        stats = tenant_mgr.get_tenant_stats("tenant1")
        assert stats['statebits_count'] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
