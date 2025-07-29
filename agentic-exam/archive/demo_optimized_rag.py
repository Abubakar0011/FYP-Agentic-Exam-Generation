#!/usr/bin/env python3
"""
Demonstration of Optimized RAG Usage in Planning Agent

This script shows how the PlanningAgent now uses RAG only when beneficial,
avoiding unnecessary overhead for simple or well-understood subjects.
"""

from agents.planning import PlanningAgent
import asyncio
from datetime import datetime

def print_section(title: str):
    """Print a formatted section header"""
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}")

def print_test_case(title: str, subject: str, topics: list, should_use_rag: bool, reason: str):
    """Print a formatted test case"""
    print(f"\n📋 {title}")
    print(f"   Subject: {subject}")
    print(f"   Topics: {topics}")
    print(f"   Should use RAG: {'✅ YES' if should_use_rag else '❌ NO'}")
    print(f"   Reason: {reason}")

async def demonstrate_optimized_rag():
    """Demonstrate the optimized RAG usage"""
    
    print_section("OPTIMIZED RAG USAGE DEMONSTRATION")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    agent = PlanningAgent()
    
    print_section("RAG DECISION LOGIC TESTS")
    
    # Test Case 1: Simple Computer Science (No RAG)
    cs_simple = ['Python Basics', 'Variables']
    should_use_rag_1 = agent._should_use_rag('Computer Science', cs_simple)
    print_test_case(
        "Test 1: Simple CS Topic",
        "Computer Science", 
        cs_simple,
        should_use_rag_1,
        "CS has high priority + built-in knowledge, simple topics"
    )
    
    # Test Case 2: Simple Math (No RAG)
    math_simple = ['Addition', 'Subtraction']
    should_use_rag_2 = agent._should_use_rag('Mathematics', math_simple)
    print_test_case(
        "Test 2: Simple Math Topic",
        "Mathematics",
        math_simple,
        should_use_rag_2,
        "Few topics, standard subject, no complexity"
    )
    
    # Test Case 3: Advanced Physics (Use RAG)
    physics_advanced = ['Quantum Field Theory', 'Particle Physics', 'String Theory', 'Loop Quantum Gravity']
    should_use_rag_3 = agent._should_use_rag('Advanced Theoretical Physics', physics_advanced)
    print_test_case(
        "Test 3: Advanced Physics",
        "Advanced Theoretical Physics",
        physics_advanced,
        should_use_rag_3,
        "'Advanced' keyword + many complex topics"
    )
    
    # Test Case 4: Specialized Subject (Use RAG)
    specialized_topics = ['Biomarker Discovery', 'Proteomics', 'Metabolomics', 'Systems Biology', 'Pharmacogenomics']
    should_use_rag_4 = agent._should_use_rag('Specialized Bioinformatics', specialized_topics)
    print_test_case(
        "Test 4: Specialized Field",
        "Specialized Bioinformatics",
        specialized_topics,
        should_use_rag_4,
        "'Specialized' keyword + unfamiliar domain + many topics"
    )
    
    print_section("ACTUAL PLANNING TESTS")
    
    # Test adaptive planning with different scenarios
    print("\n🎯 Testing Adaptive Planning...")
    
    # CS Planning (optimized)
    print("\n1. Computer Science Planning (Optimized - No RAG)")
    cs_plan = await agent.create_adaptive_plan('Python Programming', ['Variables', 'Functions'], 'Beginner', 60)
    print(f"   ✅ Plan created")
    print(f"   RAG Used: {cs_plan.get('metadata', {}).get('rag_used', False)}")
    print(f"   Efficiency: {cs_plan.get('efficiency_note', 'Standard')}")
    
    # Advanced subject planning (RAG when beneficial)
    print("\n2. Advanced Subject Planning (RAG Enhanced)")
    advanced_plan = await agent.create_adaptive_plan(
        'Graduate Quantum Mechanics', 
        ['Wave Functions', 'Operators', 'Perturbation Theory', 'Scattering Theory'], 
        'Advanced', 
        180
    )
    print(f"   ✅ Plan created")
    print(f"   RAG Used: {advanced_plan.get('metadata', {}).get('rag_used', False)}")
    enhancement = advanced_plan.get('enhancement_note', advanced_plan.get('efficiency_note', 'Standard'))
    print(f"   Enhancement: {enhancement}")
    
    print_section("SYSTEM EFFICIENCY SUMMARY")
    
    efficiency_stats = {
        "Cache entries": len(agent.curriculum_cache),
        "Planning history": len(agent.planning_history),
        "RAG initialized": agent.rag_enabled,
        "Memory usage": len(agent.memory["planning_history"])
    }
    
    for key, value in efficiency_stats.items():
        print(f"   {key}: {value}")
    
    print_section("OPTIMIZATION BENEFITS")
    
    benefits = [
        "✅ No RAG overhead for Computer Science topics (built-in expertise)",
        "✅ No RAG for simple subjects with few topics",
        "✅ Smart caching prevents repeated expensive operations",
        "✅ RAG only activates for complex/specialized subjects",
        "✅ Graceful fallbacks when RAG setup fails",
        "✅ Memory-efficient with automatic cleanup",
        "✅ Adaptive thresholds based on subject complexity"
    ]
    
    for benefit in benefits:
        print(f"   {benefit}")
    
    print_section("CONCLUSION")
    print("   🎯 RAG is now used ONLY when truly beneficial!")
    print("   🚀 System optimized for efficiency and performance")
    print("   💡 Computer Science prioritized with built-in intelligence")
    print("   ⚡ Fast processing for common use cases")

if __name__ == "__main__":
    asyncio.run(demonstrate_optimized_rag())
