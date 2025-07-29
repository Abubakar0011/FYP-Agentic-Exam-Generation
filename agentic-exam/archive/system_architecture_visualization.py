#!/usr/bin/env python3
"""
System Architecture Visualization
Shows the current solid foundation with correct RAG placement
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, ConnectionPatch
import numpy as np

def create_system_architecture_diagram():
    """Create updated system architecture diagram"""
    
    fig, ax = plt.subplots(1, 1, figsize=(14, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Colors
    cs_color = '#2E8B57'  # Sea Green for CS Priority
    rag_color = '#FF6B6B'  # Red for RAG
    simple_color = '#4ECDC4'  # Teal for Simple
    workflow_color = '#45B7D1'  # Blue for Workflow
    
    # Title
    ax.text(5, 9.5, 'AGENTIC EXAM SYSTEM - SOLID FOUNDATION', 
            fontsize=16, fontweight='bold', ha='center')
    ax.text(5, 9.1, '✅ RAG Correctly Placed | ✅ CS Prioritized | ✅ Generic System', 
            fontsize=11, ha='center', style='italic')
    
    # Workflow Orchestration (Top)
    workflow_box = FancyBboxPatch((3.5, 7.5), 3, 0.8,
                                  boxstyle="round,pad=0.1",
                                  facecolor=workflow_color,
                                  edgecolor='black',
                                  linewidth=2)
    ax.add_patch(workflow_box)
    ax.text(5, 7.9, 'LangGraph Workflow', fontsize=12, fontweight='bold', ha='center', color='white')
    ax.text(5, 7.6, 'Orchestration & State Management', fontsize=9, ha='center', color='white')
    
    # Planning Agent (Left - Simple, CS Priority)
    planning_box = FancyBboxPatch((0.5, 5.5), 2.5, 1.5,
                                  boxstyle="round,pad=0.1",
                                  facecolor=cs_color,
                                  edgecolor='black',
                                  linewidth=2)
    ax.add_patch(planning_box)
    ax.text(1.75, 6.7, 'Planning Agent', fontsize=11, fontweight='bold', ha='center', color='white')
    ax.text(1.75, 6.4, '✅ SIMPLE & FAST', fontsize=9, ha='center', color='white')
    ax.text(1.75, 6.1, '🎯 CS PRIORITIZED', fontsize=9, ha='center', color='white')
    ax.text(1.75, 5.8, '❌ NO RAG', fontsize=9, ha='center', color='white')
    
    # Retrieval Agent (Right - RAG Enabled)
    retrieval_box = FancyBboxPatch((7, 5.5), 2.5, 1.5,
                                   boxstyle="round,pad=0.1",
                                   facecolor=rag_color,
                                   edgecolor='black',
                                   linewidth=2)
    ax.add_patch(retrieval_box)
    ax.text(8.25, 6.7, 'Retrieval Agent', fontsize=11, fontweight='bold', ha='center', color='white')
    ax.text(8.25, 6.4, '✅ RAG ENABLED', fontsize=9, ha='center', color='white')
    ax.text(8.25, 6.1, '📚 Curriculum Knowledge', fontsize=8, ha='center', color='white')
    ax.text(8.25, 5.8, '🔍 Smart Context', fontsize=9, ha='center', color='white')
    
    # Question Generation (Center Left)
    generation_box = FancyBboxPatch((1, 3.5), 2, 1,
                                    boxstyle="round,pad=0.1",
                                    facecolor=simple_color,
                                    edgecolor='black',
                                    linewidth=1)
    ax.add_patch(generation_box)
    ax.text(2, 4.1, 'Question Generator', fontsize=10, fontweight='bold', ha='center')
    ax.text(2, 3.8, 'Quality Scoring', fontsize=8, ha='center')
    
    # Balancer (Center)
    balancer_box = FancyBboxPatch((4, 3.5), 2, 1,
                                  boxstyle="round,pad=0.1",
                                  facecolor=simple_color,
                                  edgecolor='black',
                                  linewidth=1)
    ax.add_patch(balancer_box)
    ax.text(5, 4.1, 'Balancer Agent', fontsize=10, fontweight='bold', ha='center')
    ax.text(5, 3.8, 'Smart Selection', fontsize=8, ha='center')
    
    # Composer (Center Right)
    composer_box = FancyBboxPatch((7, 3.5), 2, 1,
                                  boxstyle="round,pad=0.1",
                                  facecolor=simple_color,
                                  edgecolor='black',
                                  linewidth=1)
    ax.add_patch(composer_box)
    ax.text(8, 4.1, 'Exam Composer', fontsize=10, fontweight='bold', ha='center')
    ax.text(8, 3.8, '✅ Fixed Header Layout', fontsize=8, ha='center')
    
    # Subject Priority System (Bottom Left)
    priority_box = FancyBboxPatch((0.5, 1.5), 4, 1.2,
                                  boxstyle="round,pad=0.1",
                                  facecolor='#FFE4B5',
                                  edgecolor='black',
                                  linewidth=1)
    ax.add_patch(priority_box)
    ax.text(2.5, 2.4, 'Subject Priority System', fontsize=10, fontweight='bold', ha='center')
    ax.text(2.5, 2.1, '🥇 HIGH: CS, Programming, Software, AI, ML', fontsize=8, ha='center', color=cs_color)
    ax.text(2.5, 1.8, '🥈 STANDARD: Math, Physics, Biology, Chemistry', fontsize=8, ha='center')
    
    # Generic System (Bottom Right)
    generic_box = FancyBboxPatch((5.5, 1.5), 4, 1.2,
                                 boxstyle="round,pad=0.1",
                                 facecolor='#E6F3FF',
                                 edgecolor='black',
                                 linewidth=1)
    ax.add_patch(generic_box)
    ax.text(7.5, 2.4, 'Generic System Capabilities', fontsize=10, fontweight='bold', ha='center')
    ax.text(7.5, 2.1, '✅ ANY Subject | ✅ ANY Topics', fontsize=8, ha='center')
    ax.text(7.5, 1.8, '🔄 Dynamic Processing | 📄 Professional Output', fontsize=8, ha='center')
    
    # Arrows showing workflow
    # Workflow to Planning
    arrow1 = ConnectionPatch((4.5, 7.5), (2.5, 7), "data", "data",
                            arrowstyle="->", shrinkA=5, shrinkB=5, mutation_scale=20, fc="black")
    ax.add_artist(arrow1)
    
    # Workflow to Retrieval
    arrow2 = ConnectionPatch((5.5, 7.5), (7.5, 7), "data", "data",
                            arrowstyle="->", shrinkA=5, shrinkB=5, mutation_scale=20, fc="black")
    ax.add_artist(arrow2)
    
    # Planning to Generation
    arrow3 = ConnectionPatch((1.75, 5.5), (2, 4.5), "data", "data",
                            arrowstyle="->", shrinkA=5, shrinkB=5, mutation_scale=20, fc="black")
    ax.add_artist(arrow3)
    
    # Retrieval to Generation
    arrow4 = ConnectionPatch((8.25, 5.5), (2.5, 4.5), "data", "data",
                            arrowstyle="->", shrinkA=5, shrinkB=5, mutation_scale=20, fc="black")
    ax.add_artist(arrow4)
    
    # Generation to Balancer
    arrow5 = ConnectionPatch((3, 4), (4, 4), "data", "data",
                            arrowstyle="->", shrinkA=5, shrinkB=5, mutation_scale=20, fc="black")
    ax.add_artist(arrow5)
    
    # Balancer to Composer
    arrow6 = ConnectionPatch((6, 4), (7, 4), "data", "data",
                            arrowstyle="->", shrinkA=5, shrinkB=5, mutation_scale=20, fc="black")
    ax.add_artist(arrow6)
    
    # Key Improvements Box
    improvements_box = FancyBboxPatch((0.5, 0.2), 9, 0.8,
                                      boxstyle="round,pad=0.1",
                                      facecolor='#F0F8FF',
                                      edgecolor='green',
                                      linewidth=2)
    ax.add_patch(improvements_box)
    ax.text(5, 0.8, 'KEY IMPROVEMENTS IMPLEMENTED', fontsize=11, fontweight='bold', ha='center', color='green')
    ax.text(5, 0.5, '🎯 RAG moved to Retrieval Agent | 🚀 Planning Agent simplified | 📄 PDF header fixed | 💻 CS prioritization enhanced', 
            fontsize=9, ha='center')
    ax.text(5, 0.3, '✅ SOLID FOUNDATION READY FOR NEXT PHASE', fontsize=10, fontweight='bold', ha='center', color='green')
    
    plt.tight_layout()
    plt.savefig('system_architecture_updated.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return fig

def create_rag_placement_diagram():
    """Show the correct RAG placement"""
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
    
    # BEFORE (Wrong)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis('off')
    ax1.set_title('❌ BEFORE: RAG in Wrong Place', fontsize=14, fontweight='bold', color='red')
    
    # Planning with RAG (Wrong)
    wrong_box = FancyBboxPatch((2, 6), 6, 2,
                               boxstyle="round,pad=0.1",
                               facecolor='#FFB6C1',
                               edgecolor='red',
                               linewidth=2)
    ax1.add_patch(wrong_box)
    ax1.text(5, 7.5, 'Planning Agent', fontsize=12, fontweight='bold', ha='center')
    ax1.text(5, 7, '❌ RAG for simple planning', fontsize=10, ha='center', color='red')
    ax1.text(5, 6.5, '⚠️ Unnecessary complexity', fontsize=10, ha='center', color='red')
    
    # Retrieval without RAG (Wrong)
    wrong_retrieval = FancyBboxPatch((2, 3), 6, 2,
                                     boxstyle="round,pad=0.1",
                                     facecolor='#D3D3D3',
                                     edgecolor='gray',
                                     linewidth=1)
    ax1.add_patch(wrong_retrieval)
    ax1.text(5, 4.5, 'Retrieval Agent', fontsize=12, fontweight='bold', ha='center')
    ax1.text(5, 4, '❌ No curriculum knowledge', fontsize=10, ha='center', color='gray')
    ax1.text(5, 3.5, '⚠️ Limited context', fontsize=10, ha='center', color='gray')
    
    # AFTER (Correct)
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis('off')
    ax2.set_title('✅ AFTER: RAG in Right Place', fontsize=14, fontweight='bold', color='green')
    
    # Planning without RAG (Correct)
    correct_planning = FancyBboxPatch((2, 6), 6, 2,
                                      boxstyle="round,pad=0.1",
                                      facecolor='#90EE90',
                                      edgecolor='green',
                                      linewidth=2)
    ax2.add_patch(correct_planning)
    ax2.text(5, 7.5, 'Planning Agent', fontsize=12, fontweight='bold', ha='center')
    ax2.text(5, 7, '✅ Simple & Fast', fontsize=10, ha='center', color='green')
    ax2.text(5, 6.5, '🎯 CS Prioritized', fontsize=10, ha='center', color='green')
    
    # Retrieval with RAG (Correct)
    correct_retrieval = FancyBboxPatch((2, 3), 6, 2,
                                       boxstyle="round,pad=0.1",
                                       facecolor='#87CEEB',
                                       edgecolor='blue',
                                       linewidth=2)
    ax2.add_patch(correct_retrieval)
    ax2.text(5, 4.5, 'Retrieval Agent', fontsize=12, fontweight='bold', ha='center')
    ax2.text(5, 4, '✅ RAG for curriculum knowledge', fontsize=10, ha='center', color='blue')
    ax2.text(5, 3.5, '🔍 Smart context retrieval', fontsize=10, ha='center', color='blue')
    
    plt.tight_layout()
    plt.savefig('rag_placement_comparison.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return fig

if __name__ == "__main__":
    print("🎨 Creating System Architecture Visualization...")
    arch_fig = create_system_architecture_diagram()
    
    print("📊 Creating RAG Placement Comparison...")
    rag_fig = create_rag_placement_diagram()
    
    print("✅ Visualizations created:")
    print("   - system_architecture_updated.png")
    print("   - rag_placement_comparison.png")
