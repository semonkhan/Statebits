# src/statebits/visualization.py
"""
Visualization utilities for Statebits
"""

from typing import List, Dict, Any, Optional
from datetime import datetime

from .core import Statebit, StatebitsCollection

try:
    import matplotlib.pyplot as plt
    import networkx as nx
    import pandas as pd
    VISUALIZATION_AVAILABLE = True
except ImportError:
    VISUALIZATION_AVAILABLE = False
    plt = None
    nx = None
    pd = None


class StatebitsVisualizer:
    """Visualization utilities for Statebits"""
    
    @staticmethod
    def plot_timeline(statebit: Statebit, figsize: tuple = (12, 6)):
        """Plot timeline of state transitions"""
        if not VISUALIZATION_AVAILABLE:
            raise ImportError("Visualization requires matplotlib, networkx, and pandas. Install with: pip install statebits[visualization]")
        
        if not statebit.history:
            raise ValueError("No history to plot")
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=figsize, sharex=True)
        
        # Extract data
        timestamps = [t.timestamp for t in statebit.history]
        values = [t.to_value for t in statebit.history]
        confidences = [t.confidence for t in statebit.history]
        
        # Convert timestamps to datetime for better plotting
        dates = [datetime.fromtimestamp(ts) for ts in timestamps]
        
        # Plot values
        ax1.plot(dates, values, 'o-', label='State Value', linewidth=2, markersize=8)
        ax1.set_ylabel('State Value')
        ax1.set_title(f'Statebit Timeline: {statebit.identity}')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # Plot confidence
        ax2.plot(dates, confidences, 's-', color='orange', label='Confidence', linewidth=2, markersize=6)
        ax2.set_ylabel('Confidence')
        ax2.set_xlabel('Time')
        ax2.set_ylim(0, 1)
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        
        plt.tight_layout()
        return fig
    
    @staticmethod
    def plot_transition_graph(statebit: Statebit, figsize: tuple = (10, 8)):
        """Plot state transition graph"""
        if not VISUALIZATION_AVAILABLE:
            raise ImportError("Visualization requires matplotlib, networkx, and pandas. Install with: pip install statebits[visualization]")
        
        if not statebit.history:
            raise ValueError("No history to plot")
        
        fig, ax = plt.subplots(figsize=figsize)
        
        # Create directed graph
        G = nx.DiGraph()
        
        # Add nodes and edges
        for transition in statebit.history:
            G.add_edge(transition.from_value, transition.to_value, 
                      weight=transition.confidence, 
                      reason=transition.reason[:20])  # Truncate reason
        
        # Position nodes
        pos = nx.spring_layout(G, k=2, iterations=50)
        
        # Draw nodes
        nx.draw_networkx_nodes(G, pos, node_color='lightblue', 
                              node_size=1000, alpha=0.8, ax=ax)
        
        # Draw edges with weights
        edges = G.edges()
        weights = [G[u][v]['weight'] for u, v in edges]
        nx.draw_networkx_edges(G, pos, edgelist=edges, width=weights,
                              alpha=0.6, edge_color='gray', 
                              arrows=True, arrowsize=20, ax=ax)
        
        # Draw labels
        nx.draw_networkx_labels(G, pos, font_size=12, font_weight='bold', ax=ax)
        
        ax.set_title(f'State Transition Graph: {statebit.identity}')
        ax.axis('off')
        
        plt.tight_layout()
        return fig
    
    @staticmethod
    def plot_confidence_distribution(statebit: Statebit, figsize: tuple = (8, 6)):
        """Plot confidence distribution"""
        if not VISUALIZATION_AVAILABLE:
            raise ImportError("Visualization requires matplotlib, networkx, and pandas. Install with: pip install statebits[visualization]")
        
        if not statebit.history:
            raise ValueError("No history to plot")
        
        fig, ax = plt.subplots(figsize=figsize)
        
        confidences = [t.confidence for t in statebit.history]
        
        ax.hist(confidences, bins=20, alpha=0.7, color='skyblue', edgecolor='black')
        ax.set_xlabel('Confidence')
        ax.set_ylabel('Frequency')
        ax.set_title(f'Confidence Distribution: {statebit.identity}')
        ax.grid(True, alpha=0.3)
        
        # Add mean line
        mean_conf = sum(confidences) / len(confidences)
        ax.axvline(mean_conf, color='red', linestyle='--', 
                  label=f'Mean: {mean_conf:.3f}')
        ax.legend()
        
        plt.tight_layout()
        return fig
    
    @staticmethod
    def plot_collection_comparison(collection: StatebitsCollection, 
                                 metric: str = 'transitions', 
                                 figsize: tuple = (12, 8)):
        """Plot comparison across collection"""
        if not VISUALIZATION_AVAILABLE:
            raise ImportError("Visualization requires matplotlib, networkx, and pandas. Install with: pip install statebits[visualization]")
        
        if not collection:
            raise ValueError("Empty collection")
        
        fig, ax = plt.subplots(figsize=figsize)
        
        identities = []
        values = []
        
        for sb in collection:
            identities.append(sb.identity)
            
            if metric == 'transitions':
                values.append(len(sb.history))
            elif metric == 'confidence':
                avg_conf = sum(t.confidence for t in sb.history) / len(sb.history) if sb.history else 0
                values.append(avg_conf)
            elif metric == 'age':
                age = datetime.now().timestamp() - sb.created_at
                values.append(age / 3600)  # Convert to hours
        
        ax.bar(identities, values, alpha=0.7, color='lightgreen')
        ax.set_xlabel('Statebit Identity')
        ax.set_ylabel(metric.title())
        ax.set_title(f'Collection Comparison: {metric.title()}')
        ax.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        return fig
