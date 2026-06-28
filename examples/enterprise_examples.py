"""
Statebits Enterprise Features Examples
Demonstrates Multi-tenancy, RBAC, Audit Logging, Backup/Restore,
Monitoring Dashboard, Alerting, and Data Retention
"""

import asyncio
from datetime import datetime, timedelta
from statebits import Statebit


def example_multi_tenancy():
    """Example: Multi-tenancy with isolated environments"""
    print("\n" + "="*60)
    print("Example: Multi-tenancy")
    print("="*60)
    
    try:
        from statebits import TenantManager, TenantConfig
        
        # Create tenant manager
        manager = TenantManager()
        
        # Create tenants
        tenant1 = manager.create_tenant(
            tenant_id="acme_corp",
            config=TenantConfig(
                name="ACME Corporation",
                max_statebits=1000,
                max_history_per_statebit=5000,
                storage_quota_mb=100,
                features_enabled=["ml", "distributed", "encryption"]
            )
        )
        
        tenant2 = manager.create_tenant(
            tenant_id="globex_inc",
            config=TenantConfig(
                name="Globex Inc",
                max_statebits=500,
                max_history_per_statebit=2000,
                storage_quota_mb=50,
                features_enabled=["basic", "analytics"]
            )
        )
        
        print(f"Created tenant: {tenant1.tenant_id}")
        print(f"Created tenant: {tenant2.tenant_id}")
        
        # Create statebits in different tenants
        with manager.tenant_context(tenant1.tenant_id):
            sb1 = Statebit(identity="acme_sensor_1", initial_value=100)
            sb1.transition(150, "ACME data update", confidence=0.9)
            print(f"\nACME statebit value: {sb1.value}")
        
        with manager.tenant_context(tenant2.tenant_id):
            sb2 = Statebit(identity="globex_sensor_1", initial_value=200)
            sb2.transition(250, "Globex data update", confidence=0.85)
            print(f"Globex statebit value: {sb2.value}")
        
        # Get tenant statistics
        stats1 = manager.get_tenant_stats(tenant1.tenant_id)
        stats2 = manager.get_tenant_stats(tenant2.tenant_id)
        
        print(f"\nACME Stats:")
        print(f"  Statebits: {stats1['total_statebits']}")
        print(f"  Storage used: {stats1['storage_used_mb']:.2f} MB")
        
        print(f"\nGlobex Stats:")
        print(f"  Statebits: {stats2['total_statebits']}")
        print(f"  Storage used: {stats2['storage_used_mb']:.2f} MB")
        
        # List all tenants
        all_tenants = manager.list_tenants()
        print(f"\nTotal tenants: {len(all_tenants)}")
        
    except ImportError as e:
        print(f"Skipping: {e}")


def example_access_control():
    """Example: Role-Based Access Control (RBAC)"""
    print("\n" + "="*60)
    print("Example: Role-Based Access Control")
    print("="*60)
    
    try:
        from statebits import AccessControl, Role, Permission
        
        # Create access control manager
        ac = AccessControl()
        
        # Define roles
        admin_role = Role(
            name="admin",
            permissions=[
                Permission.READ,
                Permission.WRITE,
                Permission.DELETE,
                Permission.MANAGE_USERS,
                Permission.MANAGE_ROLES
            ]
        )
        
        analyst_role = Role(
            name="analyst",
            permissions=[
                Permission.READ,
                Permission.ANALYZE
            ]
        )
        
        operator_role = Role(
            name="operator",
            permissions=[
                Permission.READ,
                Permission.WRITE
            ]
        )
        
        # Register roles
        ac.register_role(admin_role)
        ac.register_role(analyst_role)
        ac.register_role(operator_role)
        
        print("Registered roles: admin, analyst, operator")
        
        # Create users
        ac.create_user("alice", roles=["admin"])
        ac.create_user("bob", roles=["analyst"])
        ac.create_user("charlie", roles=["operator"])
        
        print("\nCreated users:")
        print("  alice (admin)")
        print("  bob (analyst)")
        print("  charlie (operator)")
        
        # Create statebit with access control
        sb = Statebit(identity="protected_data", initial_value=100)
        ac.protect_statebit(sb, owner="alice")
        
        # Check permissions
        print("\n--- Permission Checks ---")
        
        # Alice (admin) can do everything
        can_write = ac.check_permission("alice", sb, Permission.WRITE)
        print(f"Alice can write: {can_write}")
        
        # Bob (analyst) can only read
        can_read = ac.check_permission("bob", sb, Permission.READ)
        can_write = ac.check_permission("bob", sb, Permission.WRITE)
        print(f"Bob can read: {can_read}, can write: {can_write}")
        
        # Charlie (operator) can read and write
        can_write = ac.check_permission("charlie", sb, Permission.WRITE)
        print(f"Charlie can write: {can_write}")
        
        # Attempt transition with access control
        print("\n--- Controlled Transitions ---")
        
        # Alice can transition
        if ac.check_permission("alice", sb, Permission.WRITE):
            sb.transition(150, "Admin update", confidence=0.9)
            print(f"Alice updated value to: {sb.value}")
        
        # Bob cannot transition
        if not ac.check_permission("bob", sb, Permission.WRITE):
            print("Bob denied write access")
        
        # Get audit log
        audit_log = ac.get_audit_log(sb.identity)
        print(f"\nAudit log entries: {len(audit_log)}")
        
    except ImportError as e:
        print(f"Skipping: {e}")


def example_audit_logging():
    """Example: Comprehensive Audit Logging"""
    print("\n" + "="*60)
    print("Example: Audit Logging")
    print("="*60)
    
    try:
        from statebits import AuditLogger, AuditLevel
        
        # Create audit logger
        logger = AuditLogger(
            storage_backend="file",
            filepath="audit.log",
            level=AuditLevel.DETAILED
        )
        
        # Create statebit with audit logging
        sb = Statebit(identity="audited_account", initial_value=1000.0)
        logger.attach(sb)
        
        print("Created audited statebit")
        
        # Make transitions (automatically logged)
        sb.transition(1500.0, "Deposit received", confidence=1.0, 
                     tags=["deposit"], metadata={"user": "alice", "source": "wire"})
        
        sb.transition(1450.0, "ATM withdrawal", confidence=1.0,
                     tags=["withdrawal"], metadata={"user": "alice", "location": "ATM_001"})
        
        sb.transition(1400.0, "Service fee", confidence=1.0,
                     tags=["fee"], metadata={"type": "monthly"})
        
        print(f"\nCurrent balance: ${sb.value}")
        
        # Query audit log
        print("\n--- Audit Log ---")
        
        # Get all entries
        all_entries = logger.get_entries(statebit_id=sb.identity)
        print(f"Total audit entries: {len(all_entries)}")
        
        # Filter by user
        alice_entries = logger.query(
            statebit_id=sb.identity,
            filters={"metadata.user": "alice"}
        )
        print(f"Alice's transactions: {len(alice_entries)}")
        
        # Filter by tag
        withdrawals = logger.query(
            statebit_id=sb.identity,
            filters={"tags": "withdrawal"}
        )
        print(f"Withdrawals: {len(withdrawals)}")
        
        # Get compliance report
        report = logger.generate_compliance_report(
            statebit_id=sb.identity,
            start_date=datetime.now() - timedelta(days=30),
            end_date=datetime.now()
        )
        
        print(f"\n--- Compliance Report ---")
        print(f"Period: {report['period']}")
        print(f"Total transactions: {report['total_transactions']}")
        print(f"Transaction types: {report['transaction_types']}")
        print(f"Compliance status: {report['status']}")
        
        # Export audit log
        logger.export(
            statebit_id=sb.identity,
            format="json",
            output_file="audit_export.json"
        )
        print("\nAudit log exported to audit_export.json")
        
    except ImportError as e:
        print(f"Skipping: {e}")


async def example_backup_restore():
    """Example: Automated Backup and Disaster Recovery"""
    print("\n" + "="*60)
    print("Example: Backup and Restore")
    print("="*60)
    
    try:
        from statebits import BackupManager, BackupConfig, BackupStrategy
        
        # Create backup manager
        backup_mgr = BackupManager(
            config=BackupConfig(
                storage_backend="local",
                backup_dir="./backups",
                strategy=BackupStrategy.INCREMENTAL,
                schedule="0 2 * * *",  # Daily at 2 AM
                retention_days=30,
                compression=True,
                encryption=True
            )
        )
        
        print("Backup manager configured")
        print("  Strategy: Incremental")
        print("  Schedule: Daily at 2 AM")
        print("  Retention: 30 days")
        
        # Create statebits
        sb1 = Statebit(identity="critical_data_1", initial_value=100)
        sb2 = Statebit(identity="critical_data_2", initial_value=200)
        
        sb1.transition(150, "Update 1", confidence=0.9)
        sb2.transition(250, "Update 2", confidence=0.85)
        
        # Register statebits for backup
        backup_mgr.register(sb1)
        backup_mgr.register(sb2)
        
        print("\nRegistered 2 statebits for backup")
        
        # Perform manual backup
        print("\n--- Creating Backup ---")
        backup_id = await backup_mgr.create_backup(
            name="manual_backup_001",
            description="Manual backup before major update"
        )
        
        print(f"Backup created: {backup_id}")
        
        # Make more changes
        sb1.transition(200, "Major update", confidence=0.95)
        sb2.transition(300, "Major update", confidence=0.95)
        
        print(f"\nAfter changes:")
        print(f"  sb1 value: {sb1.value}")
        print(f"  sb2 value: {sb2.value}")
        
        # List backups
        backups = backup_mgr.list_backups()
        print(f"\nAvailable backups: {len(backups)}")
        for backup in backups:
            print(f"  {backup['id']}: {backup['name']} ({backup['size_mb']:.2f} MB)")
        
        # Restore from backup
        print("\n--- Restoring from Backup ---")
        restored = await backup_mgr.restore_backup(
            backup_id=backup_id,
            statebits=[sb1.identity, sb2.identity]
        )
        
        print(f"Restored {len(restored)} statebits")
        print(f"  sb1 value: {restored[0].value}")
        print(f"  sb2 value: {restored[1].value}")
        
        # Verify backup integrity
        is_valid = await backup_mgr.verify_backup(backup_id)
        print(f"\nBackup integrity: {'Valid' if is_valid else 'Invalid'}")
        
        # Get backup statistics
        stats = backup_mgr.get_statistics()
        print(f"\n--- Backup Statistics ---")
        print(f"Total backups: {stats['total_backups']}")
        print(f"Total size: {stats['total_size_mb']:.2f} MB")
        print(f"Last backup: {stats['last_backup_time']}")
        
    except ImportError as e:
        print(f"Skipping: {e}")


async def example_monitoring_dashboard():
    """Example: Web-based Monitoring Dashboard"""
    print("\n" + "="*60)
    print("Example: Monitoring Dashboard")
    print("="*60)
    
    try:
        from statebits import MonitoringDashboard, DashboardConfig
        
        # Create dashboard
        dashboard = MonitoringDashboard(
            config=DashboardConfig(
                host="0.0.0.0",
                port=8080,
                refresh_interval=5,
                enable_auth=True,
                theme="dark"
            )
        )
        
        print("Dashboard configured at http://localhost:8080")
        
        # Create statebits to monitor
        cpu = Statebit(identity="cpu_usage", initial_value=0.2)
        memory = Statebit(identity="memory_usage", initial_value=0.4)
        disk = Statebit(identity="disk_usage", initial_value=0.6)
        
        # Register statebits
        dashboard.register(cpu, category="system", display_name="CPU Usage")
        dashboard.register(memory, category="system", display_name="Memory Usage")
        dashboard.register(disk, category="system", display_name="Disk Usage")
        
        print("\nRegistered 3 statebits for monitoring")
        
        # Add custom metrics
        dashboard.add_metric(
            name="total_transitions",
            query=lambda: sum(len(sb.history) for sb in [cpu, memory, disk]),
            display_type="counter"
        )
        
        dashboard.add_metric(
            name="avg_confidence",
            query=lambda: sum(sb.get_statistics()['average_confidence'] 
                            for sb in [cpu, memory, disk]) / 3,
            display_type="gauge"
        )
        
        print("Added custom metrics")
        
        # Create dashboard widgets
        dashboard.add_widget(
            widget_type="line_chart",
            title="System Resources Over Time",
            statebits=[cpu.identity, memory.identity, disk.identity],
            time_range="1h"
        )
        
        dashboard.add_widget(
            widget_type="gauge",
            title="Current CPU Usage",
            statebit=cpu.identity,
            thresholds={"warning": 0.7, "critical": 0.9}
        )
        
        dashboard.add_widget(
            widget_type="table",
            title="Recent Transitions",
            statebits=[cpu.identity, memory.identity, disk.identity],
            columns=["timestamp", "statebit", "value", "confidence"]
        )
        
        print("Created dashboard widgets")
        
        # Simulate some activity
        print("\n--- Simulating Activity ---")
        for i in range(5):
            cpu.transition(0.2 + i * 0.1, f"CPU update {i}", confidence=0.9)
            memory.transition(0.4 + i * 0.05, f"Memory update {i}", confidence=0.85)
            disk.transition(0.6 + i * 0.02, f"Disk update {i}", confidence=0.95)
        
        # Get dashboard snapshot
        snapshot = dashboard.get_snapshot()
        print(f"\nDashboard snapshot:")
        print(f"  Active statebits: {snapshot['active_statebits']}")
        print(f"  Total transitions: {snapshot['total_transitions']}")
        print(f"  Avg confidence: {snapshot['avg_confidence']:.2f}")
        
        # Export dashboard configuration
        dashboard.export_config("dashboard_config.json")
        print("\nDashboard config exported")
        
        # Start dashboard server (non-blocking for example)
        print("\nDashboard ready. Access at http://localhost:8080")
        print("(In production, call: await dashboard.start())")
        
    except ImportError as e:
        print(f"Skipping: {e}")


def example_alerting_system():
    """Example: Configurable Alerting System"""
    print("\n" + "="*60)
    print("Example: Alerting System")
    print("="*60)
    
    try:
        from statebits import AlertManager, Alert, AlertCondition, AlertChannel
        
        # Create alert manager
        alert_mgr = AlertManager()
        
        # Configure alert channels
        email_channel = AlertChannel(
            type="email",
            config={"recipients": ["admin@example.com"], "smtp_server": "smtp.example.com"}
        )
        
        slack_channel = AlertChannel(
            type="slack",
            config={"webhook_url": "https://hooks.slack.com/...", "channel": "#alerts"}
        )
        
        sms_channel = AlertChannel(
            type="sms",
            config={"phone_numbers": ["+1234567890"], "provider": "twilio"}
        )
        
        alert_mgr.add_channel("email", email_channel)
        alert_mgr.add_channel("slack", slack_channel)
        alert_mgr.add_channel("sms", sms_channel)
        
        print("Configured alert channels: email, slack, sms")
        
        # Create statebit to monitor
        temperature = Statebit(identity="server_temp", initial_value=45.0)
        
        # Define alerts
        warning_alert = Alert(
            name="high_temperature_warning",
            condition=AlertCondition(
                field="value",
                operator=">",
                threshold=70.0
            ),
            severity="warning",
            channels=["email", "slack"],
            message="Server temperature is high: {value}°C"
        )
        
        critical_alert = Alert(
            name="critical_temperature",
            condition=AlertCondition(
                field="value",
                operator=">",
                threshold=85.0
            ),
            severity="critical",
            channels=["email", "slack", "sms"],
            message="CRITICAL: Server temperature: {value}°C"
        )
        
        confidence_alert = Alert(
            name="low_confidence",
            condition=AlertCondition(
                field="confidence",
                operator="<",
                threshold=0.5
            ),
            severity="info",
            channels=["slack"],
            message="Low confidence reading: {confidence}"
        )
        
        # Register alerts
        alert_mgr.register_alert(temperature, warning_alert)
        alert_mgr.register_alert(temperature, critical_alert)
        alert_mgr.register_alert(temperature, confidence_alert)
        
        print("\nRegistered 3 alerts for temperature monitoring")
        
        # Simulate temperature changes
        print("\n--- Simulating Temperature Changes ---")
        
        temperature.transition(55.0, "Normal operation", confidence=0.9)
        print(f"Temperature: {temperature.value}°C - No alerts")
        
        temperature.transition(75.0, "Load increased", confidence=0.85)
        print(f"Temperature: {temperature.value}°C - WARNING alert triggered")
        
        temperature.transition(90.0, "Cooling failure", confidence=0.8)
        print(f"Temperature: {temperature.value}°C - CRITICAL alert triggered")
        
        temperature.transition(50.0, "Cooling restored", confidence=0.4)
        print(f"Temperature: {temperature.value}°C - Low confidence alert")
        
        # Get alert history
        history = alert_mgr.get_alert_history(temperature.identity)
        print(f"\n--- Alert History ---")
        print(f"Total alerts triggered: {len(history)}")
        for alert in history:
            print(f"  {alert['timestamp']}: {alert['name']} ({alert['severity']})")
        
        # Get alert statistics
        stats = alert_mgr.get_statistics()
        print(f"\n--- Alert Statistics ---")
        print(f"Total alerts: {stats['total_alerts']}")
        print(f"By severity:")
        for severity, count in stats['by_severity'].items():
            print(f"  {severity}: {count}")
        
        # Configure alert suppression
        alert_mgr.suppress_alert(
            alert_name="high_temperature_warning",
            duration_minutes=30,
            reason="Maintenance window"
        )
        print("\nSuppressed warning alerts for 30 minutes")
        
    except ImportError as e:
        print(f"Skipping: {e}")


async def example_data_retention():
    """Example: Data Retention Policies"""
    print("\n" + "="*60)
    print("Example: Data Retention Policies")
    print("="*60)
    
    try:
        from statebits import RetentionManager, RetentionPolicy, ArchiveStrategy
        
        # Create retention manager
        retention_mgr = RetentionManager()
        
        # Define retention policies
        short_term_policy = RetentionPolicy(
            name="short_term",
            retention_days=30,
            archive_after_days=7,
            archive_strategy=ArchiveStrategy.COMPRESS,
            delete_after_archive=False
        )
        
        long_term_policy = RetentionPolicy(
            name="long_term",
            retention_days=365,
            archive_after_days=90,
            archive_strategy=ArchiveStrategy.COLD_STORAGE,
            delete_after_archive=False
        )
        
        compliance_policy = RetentionPolicy(
            name="compliance",
            retention_days=2555,  # 7 years
            archive_after_days=365,
            archive_strategy=ArchiveStrategy.IMMUTABLE,
            delete_after_archive=False,
            compliance_mode=True
        )
        
        # Register policies
        retention_mgr.register_policy(short_term_policy)
        retention_mgr.register_policy(long_term_policy)
        retention_mgr.register_policy(compliance_policy)
        
        print("Registered retention policies:")
        print("  short_term: 30 days")
        print("  long_term: 365 days")
        print("  compliance: 7 years")
        
        # Create statebits with different policies
        temp_data = Statebit(identity="temp_sensor", initial_value=20.0)
        user_data = Statebit(identity="user_activity", initial_value=0)
        financial_data = Statebit(identity="transactions", initial_value=0)
        
        retention_mgr.apply_policy(temp_data, "short_term")
        retention_mgr.apply_policy(user_data, "long_term")
        retention_mgr.apply_policy(financial_data, "compliance")
        
        print("\nApplied policies to statebits")
        
        # Simulate data over time
        print("\n--- Simulating Data Lifecycle ---")
        
        # Add transitions
        for i in range(100):
            temp_data.transition(20.0 + i * 0.1, f"Reading {i}", confidence=0.9)
        
        print(f"Created {len(temp_data.history)} transitions")
        
        # Run retention check
        print("\n--- Running Retention Check ---")
        results = await retention_mgr.run_retention_check()
        
        print(f"Statebits checked: {results['checked']}")
        print(f"Transitions archived: {results['archived']}")
        print(f"Transitions deleted: {results['deleted']}")
        print(f"Storage freed: {results['storage_freed_mb']:.2f} MB")
        
        # Get retention status
        status = retention_mgr.get_status(temp_data.identity)
        print(f"\n--- Retention Status (temp_sensor) ---")
        print(f"Policy: {status['policy']}")
        print(f"Active transitions: {status['active_transitions']}")
        print(f"Archived transitions: {status['archived_transitions']}")
        print(f"Days until archive: {status['days_until_archive']}")
        print(f"Days until deletion: {status['days_until_deletion']}")
        
        # Manual archive
        print("\n--- Manual Archive ---")
        archived_count = await retention_mgr.archive_statebit(
            temp_data.identity,
            older_than_days=1
        )
        print(f"Archived {archived_count} transitions")
        
        # Get archive statistics
        stats = retention_mgr.get_statistics()
        print(f"\n--- Retention Statistics ---")
        print(f"Total statebits managed: {stats['total_statebits']}")
        print(f"Total archived: {stats['total_archived']}")
        print(f"Archive storage: {stats['archive_storage_mb']:.2f} MB")
        print(f"Active storage: {stats['active_storage_mb']:.2f} MB")
        
    except ImportError as e:
        print(f"Skipping: {e}")


async def example_complete_enterprise_setup():
    """Example: Complete Enterprise Setup"""
    print("\n" + "="*60)
    print("Example: Complete Enterprise Setup")
    print("="*60)
    
    try:
        from statebits import (
            TenantManager, AccessControl, AuditLogger,
            BackupManager, MonitoringDashboard, AlertManager,
            RetentionManager, EnterpriseConfig
        )
        
        # Configure enterprise features
        config = EnterpriseConfig(
            multi_tenancy=True,
            access_control=True,
            audit_logging=True,
            backup_enabled=True,
            monitoring_enabled=True,
            alerting_enabled=True,
            retention_enabled=True
        )
        
        print("Enterprise configuration:")
        print(f"  Multi-tenancy: {config.multi_tenancy}")
        print(f"  Access control: {config.access_control}")
        print(f"  Audit logging: {config.audit_logging}")
        print(f"  Backup: {config.backup_enabled}")
        print(f"  Monitoring: {config.monitoring_enabled}")
        print(f"  Alerting: {config.alerting_enabled}")
        print(f"  Retention: {config.retention_enabled}")
        
        # Initialize all components
        tenant_mgr = TenantManager()
        access_control = AccessControl()
        audit_logger = AuditLogger()
        backup_mgr = BackupManager()
        dashboard = MonitoringDashboard()
        alert_mgr = AlertManager()
        retention_mgr = RetentionManager()
        
        print("\nAll enterprise components initialized")
        
        # Create tenant
        tenant = tenant_mgr.create_tenant("enterprise_demo")
        
        with tenant_mgr.tenant_context(tenant.tenant_id):
            # Create users with roles
            access_control.create_user("admin", roles=["admin"])
            access_control.create_user("operator", roles=["operator"])
            
            # Create statebit
            sb = Statebit(identity="enterprise_data", initial_value=1000)
            
            # Apply all enterprise features
            access_control.protect_statebit(sb, owner="admin")
            audit_logger.attach(sb)
            backup_mgr.register(sb)
            dashboard.register(sb)
            alert_mgr.register_alert(sb, Alert(name="threshold_alert"))
            retention_mgr.apply_policy(sb, "long_term")
            
            print("\nEnterprise features applied to statebit")
            
            # Perform operations
            sb.transition(1500, "Enterprise update", confidence=0.95)
            
            # Get comprehensive status
            print("\n--- Enterprise Status ---")
            print(f"Tenant: {tenant.tenant_id}")
            print(f"Statebit: {sb.identity}")
            print(f"Value: {sb.value}")
            print(f"Access protected: Yes")
            print(f"Audit logging: Active")
            print(f"Backup registered: Yes")
            print(f"Monitoring: Active")
            print(f"Alerts configured: Yes")
            print(f"Retention policy: long_term")
        
        print("\n✓ Enterprise setup complete!")
        
    except ImportError as e:
        print(f"Skipping: {e}")


def main():
    """Run all enterprise examples"""
    print("\n" + "="*60)
    print("STATEBITS ENTERPRISE FEATURES EXAMPLES")
    print("="*60)
    
    # Synchronous examples
    sync_examples = [
        example_multi_tenancy,
        example_access_control,
        example_audit_logging,
        example_alerting_system,
    ]
    
    for example in sync_examples:
        try:
            example()
        except Exception as e:
            print(f"\nError in {example.__name__}: {e}")
            import traceback
            traceback.print_exc()
    
    # Async examples
    async_examples = [
        example_backup_restore,
        example_monitoring_dashboard,
        example_data_retention,
        example_complete_enterprise_setup,
    ]
    
    for example in async_examples:
        try:
            asyncio.run(example())
        except Exception as e:
            print(f"\nError in {example.__name__}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print("All enterprise examples completed!")
    print("="*60)


if __name__ == "__main__":
    main()
