# statebits/graphql_api.py
"""
GraphQL API for querying and mutating Statebits.
"""

from typing import List, Optional, Any
import json

try:
    import strawberry
    from strawberry.types import Info
    _has_strawberry = True
except ImportError:
    _has_strawberry = False

from .exceptions import StatebitError


class GraphQLError(StatebitError):
    """GraphQL operation errors"""
    pass


if _has_strawberry:
    @strawberry.type
    class StateTransitionType:
        """GraphQL type for state transitions"""
        transition_id: str
        from_value: strawberry.scalars.JSON
        to_value: strawberry.scalars.JSON
        reason: str
        timestamp: float
        confidence: float
        source: Optional[str]
        tags: List[str]
        metadata: strawberry.scalars.JSON
    
    @strawberry.type
    class StatebitType:
        """GraphQL type for Statebit"""
        identity: str
        description: str
        value: strawberry.scalars.JSON
        statebit_type: str
        version: int
        created_at: float
        is_frozen: bool
        history: List[StateTransitionType]
        
        @strawberry.field
        def statistics(self) -> strawberry.scalars.JSON:
            """Get statebit statistics"""
            return {}
    
    @strawberry.type
    class Query:
        """GraphQL queries"""
        
        @strawberry.field
        async def statebit(
            self,
            identity: str
        ) -> Optional[StatebitType]:
            """Get a single statebit by identity"""
            # Implementation would fetch from registry
            return None
        
        @strawberry.field
        async def statebits(
            self,
            identities: Optional[List[str]] = None,
            tags: Optional[List[str]] = None,
            statebit_type: Optional[str] = None,
            limit: int = 100,
            offset: int = 0
        ) -> List[StatebitType]:
            """Query multiple statebits with filtering"""
            return []
    
    @strawberry.type
    class Mutation:
        """GraphQL mutations"""
        
        @strawberry.mutation
        async def transition(
            self,
            identity: str,
            new_value: strawberry.scalars.JSON,
            reason: str,
            confidence: float = 1.0,
            tags: Optional[List[str]] = None
        ) -> StatebitType:
            """Execute a state transition"""
            raise NotImplementedError("Mutation not implemented")
    
    @strawberry.type
    class Subscription:
        """GraphQL subscriptions for real-time updates"""
        
        @strawberry.subscription
        async def state_changes(
            self,
            identity: Optional[str] = None,
            tags: Optional[List[str]] = None
        ) -> StateTransitionType:
            """Subscribe to state changes"""
            # Placeholder - would yield transitions
            yield None
    
    schema = strawberry.Schema(
        query=Query,
        mutation=Mutation,
        subscription=Subscription
    )


def create_graphql_router():
    """Create GraphQL router for FastAPI integration"""
    if not _has_strawberry:
        raise ImportError("strawberry-graphql is required. Install with: pip install strawberry-graphql[fastapi]")
    
    from strawberry.fastapi import GraphQLRouter
    return GraphQLRouter(schema)


__all__ = ['GraphQLError', 'create_graphql_router']

if _has_strawberry:
    __all__.extend(['schema', 'Query', 'Mutation', 'Subscription'])
