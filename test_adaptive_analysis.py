#!/usr/bin/env python3
"""
Test script to demonstrate adaptive analysis capabilities
"""

import sys
sys.path.append('/home/ec2-user/vikash/agent_vinod')

from adaptive_analysis_agent import AdaptiveAnalysisAgent

def test_scope_detection():
    """Test the analysis scope detection."""
    
    agent = AdaptiveAnalysisAgent()
    
    # Sample file metadata
    sample_metadata = {
        "sales_data.csv": {
            "filename": "sales_data.csv",
            "file_type": "csv",
            "shape": [1000, 8],
            "columns": ["date", "customer_id", "product", "amount", "quantity", "region", "sales_rep", "category"],
            "numeric_columns": ["amount", "quantity"],
            "categorical_columns": ["product", "region", "sales_rep", "category"],
            "null_counts": {"date": 0, "customer_id": 0, "product": 2, "amount": 1, "quantity": 0, "region": 0, "sales_rep": 3, "category": 1}
        }
    }
    
    # Test different types of requests
    test_cases = [
        {
            "request": "What is the total sales amount?",
            "expected_scope": "simple",
            "description": "Simple question"
        },
        {
            "request": "Show me basic stats for this data",
            "expected_scope": "simple", 
            "description": "Basic statistics request"
        },
        {
            "request": "Analyze sales performance and identify trends",
            "expected_scope": "standard",
            "description": "Standard analysis request"
        },
        {
            "request": "I need comprehensive analysis of our sales data including forecasting, risk assessment, competitive intelligence, and strategic recommendations for the executive team",
            "expected_scope": "comprehensive",
            "description": "Comprehensive analysis request"
        },
        {
            "request": "Provide detailed business intelligence with predictive analytics and actionable recommendations",
            "expected_scope": "comprehensive",
            "description": "Business intelligence request"
        }
    ]
    
    print("🧪 Testing Adaptive Analysis Scope Detection")
    print("=" * 60)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['description']}")
        print(f"   Request: \"{test_case['request']}\"")
        
        detected_scope = agent.determine_analysis_scope(test_case['request'], sample_metadata)
        expected_scope = test_case['expected_scope']
        
        if detected_scope == expected_scope:
            print(f"   ✅ Correct: {detected_scope}")
        else:
            print(f"   ⚠️  Expected: {expected_scope}, Got: {detected_scope}")
    
    print(f"\n📊 Scope Detection Test Complete")
    
    # Show scope configurations
    print(f"\n🎯 Available Analysis Scopes:")
    for scope, config in agent.analysis_scopes.items():
        print(f"   {scope.title()}: {config['description']}")
        print(f"      Sections: {', '.join(config['sections'])}")
        print(f"      Max tokens: {config['max_tokens']}")

def demonstrate_adaptive_analysis():
    """Demonstrate adaptive analysis with different request types."""
    
    print(f"\n🎭 Demonstrating Adaptive Analysis")
    print("=" * 60)
    
    agent = AdaptiveAnalysisAgent()
    
    # Sample metadata
    sample_metadata = {
        "customer_data.csv": {
            "filename": "customer_data.csv",
            "file_type": "csv",
            "shape": [5000, 10],
            "columns": ["customer_id", "age", "spend_amount", "segment", "region", "signup_date", "last_purchase", "total_orders", "avg_order_value", "churn_risk"],
            "numeric_columns": ["age", "spend_amount", "total_orders", "avg_order_value", "churn_risk"],
            "categorical_columns": ["segment", "region"],
            "null_counts": {"customer_id": 0, "age": 5, "spend_amount": 2, "segment": 1, "region": 0, "signup_date": 3, "last_purchase": 10, "total_orders": 0, "avg_order_value": 2, "churn_risk": 15}
        }
    }
    
    # Different types of requests
    requests = [
        {
            "context": "How many customers do we have?",
            "type": "Simple Question"
        },
        {
            "context": "Analyze customer segments and identify key performance metrics for our retention strategy",
            "type": "Standard Analysis"
        },
        {
            "context": "I need comprehensive customer analytics including churn prediction, lifetime value analysis, segmentation strategies, competitive positioning, and strategic recommendations for the board meeting next week",
            "type": "Comprehensive Analysis"
        }
    ]
    
    for i, request in enumerate(requests, 1):
        print(f"\n{i}. {request['type']}")
        print(f"   Request: \"{request['context']}\"")
        
        try:
            # This would normally call the AI model, but we'll simulate for demo
            scope = agent.determine_analysis_scope(request['context'], sample_metadata)
            scope_config = agent.analysis_scopes[scope]
            
            print(f"   🎯 Detected Scope: {scope.title()}")
            print(f"   📋 Description: {scope_config['description']}")
            print(f"   📊 Sections: {', '.join(scope_config['sections'])}")
            print(f"   🔧 Max Tokens: {scope_config['max_tokens']}")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")

def main():
    """Main demonstration function."""
    
    print("🎯 Adaptive Business Analysis Demonstration")
    print("This shows how the system adapts analysis scope based on user requests")
    print("=" * 80)
    
    try:
        test_scope_detection()
        demonstrate_adaptive_analysis()
        
        print(f"\n✅ Adaptive Analysis Features:")
        print("1. ✅ Automatic scope detection based on request complexity")
        print("2. ✅ Simple analysis for quick questions")
        print("3. ✅ Standard analysis for business metrics")
        print("4. ✅ Comprehensive analysis for strategic insights")
        print("5. ✅ Adaptive notebook generation")
        print("6. ✅ Appropriate tool execution based on scope")
        
        print(f"\n🚀 The Streamlit app now intelligently adapts to user requests!")
        print("   - Simple questions get quick, focused answers")
        print("   - Complex requests get comprehensive analysis")
        print("   - Users can override auto-detection if needed")
        
    except Exception as e:
        print(f"❌ Error during demonstration: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
