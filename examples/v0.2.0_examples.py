"""
Statebits v0.2.0 Enhanced Features Examples
"""

import asyncio


async def async_example():
    """Example: Async Support"""
    print("\n=== Async Support Example ===")
    from statebits import AsyncStatebit
    
    mood = AsyncStatebit(identity="user_mood", initial_value="neutral")
    
    await mood.transition("happy", "Good news received", confidence=0.9)
    await mood.transition("excited", "Won lottery", confidence=0.95)
    await mood.transition("calm", "Took a break", confidence=0.7)
    
    print(f"Current mood: {mood.value}")
    print(f"Total transitions: {len(mood.history)}")
    print(mood.explain(depth=3))


async def distributed_example():
    """Example: Distributed State (requires Redis)"""
    print("\n=== Distributed State Example ===")
    try:
        from statebits import DistributedStatebit
        
        # Create distributed statebit
        mood = DistributedStatebit(
            identity="shared_mood",
            redis_url="redis://localhost:6379",
            initial_value="neutral"
        )
        
        await mood.connect()
        
        try:
            await mood.transition("happy", "Distributed update")
            print(f"Distributed mood: {mood.value}")
        finally:
            await mood.disconnect()
    
    except ImportError:
        print("Redis not available. Install with: pip install redis")
    except Exception as e:
        print(f"Redis connection failed: {e}")


async def encryption_example():
    """Example: Encryption"""
    print("\n=== Encryption Example ===")
    try:
        from statebits import EncryptedStatebit, EncryptionManager
        
        # Create encryption manager
        encryption = EncryptionManager(key_derivation_password="my-secret-password")
        
        # Create encrypted statebit
        sensitive_data = EncryptedStatebit(
            identity="sensitive",
            initial_value="secret-value",
            encryption_manager=encryption
        )
        
        await sensitive_data.transition("new-secret", "Update sensitive data")
        
        print(f"Encrypted value (stored): {sensitive_data.value}")
        print(f"Decrypted value (retrieved): {sensitive_data.get_value()}")
    
    except ImportError:
        print("Cryptography not available. Install with: pip install cryptography")


async def configuration_example():
    """Example: Configuration"""
    print("\n=== Configuration Example ===")
    from statebits import configure_v2, RedisConfig, EncryptionConfig
    
    # Configure v0.2.0 features
    configure_v2(
        redis=RedisConfig(
            url="redis://localhost:6379",
            namespace="myapp",
            ttl=3600
        ),
        encryption=EncryptionConfig(
            enabled=True,
            key_source="env",
            key_env_var="STATEBITS_KEY"
        )
    )
    
    print("Configuration applied successfully!")


async def main():
    """Run all examples"""
    print("Statebits v0.2.0 Enhanced Features Examples")
    print("=" * 50)
    
    await async_example()
    await configuration_example()
    await encryption_example()
    await distributed_example()
    
    print("\n" + "=" * 50)
    print("Examples complete!")


if __name__ == "__main__":
    asyncio.run(main())
