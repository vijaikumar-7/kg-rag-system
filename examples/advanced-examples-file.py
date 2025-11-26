#!/usr/bin/env python3
"""
KG-RAG System - Advanced Examples & Use Cases
Save as: kg-rag-system/examples/advanced_examples.py
Run: python examples/advanced_examples.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.main import KGRAGSystem
import time


def academic_research_assistant():
    """Academic Research Assistant - Understanding papers and citations"""
    print("\n" + "="*70)
    print("EXAMPLE 1: Academic Research Assistant")
    print("="*70 + "\n")
    
    system = KGRAGSystem(model_name="llama3.2")
    
    # Create sample research papers
    papers = {
        "transformer_paper.txt": """
        Title: Attention Is All You Need
        Authors: Vaswani et al.
        Year: 2017
        
        Abstract: We propose the Transformer, a new simple network architecture
        based solely on attention mechanisms. The Transformer allows for 
        significantly more parallelization than recurrent neural networks.
        
        Key Concepts: Self-attention, Multi-head attention, Positional encoding
        Impact: Revolutionized NLP, enabled BERT and GPT models
        Citations: 50,000+ citations
        """,
        
        "bert_paper.txt": """
        Title: BERT: Pre-training of Deep Bidirectional Transformers
        Authors: Devlin et al.
        Year: 2018
        
        Abstract: BERT pre-trains deep bidirectional representations by jointly
        conditioning on both left and right context. Built on Transformer architecture.
        
        Key Concepts: Masked Language Modeling, Next Sentence Prediction
        Impact: State-of-art on 11 NLP tasks
        Citations: Cites "Attention Is All You Need"
        """,
        
        "gpt_paper.txt": """
        Title: Language Models are Few-Shot Learners (GPT-3)
        Authors: Brown et al.
        Year: 2020
        
        Abstract: Scaling up language models greatly improves task-agnostic,
        few-shot performance. GPT-3 uses Transformer decoder with 175B parameters.
        
        Key Concepts: Few-shot learning, In-context learning, Scaling laws
        Impact: Demonstrated emergent capabilities at scale
        Citations: Builds on Transformer and GPT-2 architectures
        """
    }
    
    # Write papers
    os.makedirs("data/papers", exist_ok=True)
    paper_paths = []
    for filename, content in papers.items():
        path = f"data/papers/{filename}"
        with open(path, 'w') as f:
            f.write(content)
        paper_paths.append(path)
    
    print("[1] Processing research papers...")
    system.add_documents(paper_paths)
    
    # Research queries
    queries = [
        "What is the relationship between BERT and Transformers?",
        "How did attention mechanisms evolve from 2017 to 2020?",
        "What are the key differences between BERT and GPT?",
        "Which papers built upon the Transformer architecture?"
    ]
    
    print("\n[2] Answering research questions...\n")
    for i, query in enumerate(queries, 1):
        print(f"\n{'─'*70}")
        print(f"Question {i}: {query}")
        print('─'*70)
        
        result = system.query(query, verbose=False)
        print(f"\n{result['response']}\n")
        
        if result['entities']:
            print("📚 Key Entities:")
            for entity in result['entities'][:5]:
                print(f"  • {entity['text']} ({entity['type']})")
    
    print("\n[3] Exporting citation network...")
    system.export_graph("data/papers/citation_network.json")
    
    print("\n✓ Research assistant example complete!")
    return system


def legal_document_analyzer():
    """Legal Document Analysis - Cases, statutes, and precedents"""
    print("\n" + "="*70)
    print("EXAMPLE 2: Legal Document Analysis")
    print("="*70 + "\n")
    
    system = KGRAGSystem()
    
    # Sample legal documents
    legal_docs = {
        "case_law.txt": """
        Case: Smith v. Jones (2020)
        Court: Supreme Court
        
        Facts: Plaintiff John Smith filed lawsuit against ABC Corporation
        alleging breach of contract. Contract dated January 1, 2019, specified
        delivery terms that were allegedly not met.
        
        Holdings: Court ruled in favor of plaintiff, citing precedent from
        Johnson v. Williams (2015) and Uniform Commercial Code § 2-601.
        
        Damages: $500,000 compensatory damages plus attorney fees.
        
        Legal Principles: Material breach, Perfect tender rule, Contractual obligations
        """,
        
        "statute.txt": """
        Uniform Commercial Code § 2-601: Buyer's Rights on Improper Delivery
        
        Subject to provisions of this Article on breach in installment contracts,
        if goods or tender of delivery fail in any respect to conform to contract,
        buyer may reject the whole.
        
        Related Statutes: § 2-602 (Manner of Rightful Rejection)
        Case Law: Applied in Smith v. Jones (2020), Wilson v. Corp (2018)
        
        Interpretation: Perfect tender rule allows buyer to reject non-conforming goods
        """
    }
    
    # Process documents
    os.makedirs("data/legal", exist_ok=True)
    paths = []
    for name, content in legal_docs.items():
        path = f"data/legal/{name}"
        with open(path, 'w') as f:
            f.write(content)
        paths.append(path)
    
    print("[1] Processing legal documents...")
    system.add_documents(paths)
    
    # Legal queries
    queries = [
        "What were the key findings in Smith v. Jones?",
        "What statutes apply to breach of contract cases?",
        "What damages were awarded in Smith v. Jones?",
        "What is the relationship between UCC § 2-601 and Smith v. Jones?"
    ]
    
    print("\n[2] Analyzing legal questions...\n")
    for query in queries:
        result = system.query(query, verbose=False)
        print(f"Q: {query}")
        print(f"A: {result['response'][:300]}...\n")
    
    stats = system.get_statistics()
    print(f"[3] Legal Knowledge Graph: {stats['total_entities']} entities, {stats['total_relationships']} relationships")
    
    print("\n✓ Legal analysis complete!")
    return system


def medical_knowledge_base():
    """Medical Knowledge Base - Diseases, symptoms, treatments"""
    print("\n" + "="*70)
    print("EXAMPLE 3: Medical Knowledge Base")
    print("="*70 + "\n")
    
    system = KGRAGSystem()
    
    # Medical documents
    medical_docs = {
        "diabetes.txt": """
        Disease: Type 2 Diabetes Mellitus
        ICD-10: E11
        
        Description: Chronic metabolic disorder characterized by high blood
        glucose levels due to insulin resistance and relative insulin deficiency.
        
        Symptoms: Increased thirst (polydipsia), frequent urination (polyuria),
        increased hunger (polyphagia), fatigue, blurred vision, slow wound healing.
        
        Risk Factors: Obesity, sedentary lifestyle, family history, age > 45,
        hypertension, dyslipidemia.
        
        Diagnosis: Fasting plasma glucose ≥126 mg/dL, HbA1c ≥6.5%, or random
        plasma glucose ≥200 mg/dL with symptoms.
        
        Treatment: Lifestyle modifications (diet, exercise), oral antidiabetic
        medications (metformin, sulfonylureas), insulin therapy if needed.
        
        Complications: Diabetic retinopathy, nephropathy, neuropathy,
        cardiovascular disease, foot ulcers.
        
        Related Conditions: Metabolic syndrome, hypertension, obesity.
        """,
        
        "hypertension.txt": """
        Disease: Essential Hypertension
        ICD-10: I10
        
        Description: Persistent elevation of blood pressure ≥130/80 mmHg without
        identifiable secondary cause.
        
        Symptoms: Often asymptomatic ("silent killer"), may present with headache,
        dizziness, or nosebleeds in severe cases.
        
        Risk Factors: Age, family history, obesity, high sodium intake, physical
        inactivity, excessive alcohol, stress.
        
        Diagnosis: Multiple blood pressure readings on different occasions showing
        consistent elevation.
        
        Treatment: Lifestyle modifications (DASH diet, weight loss, exercise,
        sodium restriction), antihypertensive medications (ACE inhibitors,
        ARBs, calcium channel blockers, diuretics).
        
        Complications: Stroke, myocardial infarction, heart failure, chronic
        kidney disease, retinopathy.
        
        Related Conditions: Diabetes mellitus, hyperlipidemia, metabolic syndrome.
        """
    }
    
    # Process medical documents
    os.makedirs("data/medical", exist_ok=True)
    paths = []
    for name, content in medical_docs.items():
        path = f"data/medical/{name}"
        with open(path, 'w') as f:
            f.write(content)
        paths.append(path)
    
    print("[1] Building medical knowledge base...")
    system.add_documents(paths)
    
    # Medical queries
    queries = [
        "What are the symptoms of Type 2 Diabetes?",
        "How are diabetes and hypertension related?",
        "What medications treat hypertension?",
        "What complications arise from diabetes?",
        "What lifestyle changes help both conditions?"
    ]
    
    print("\n[2] Answering medical questions...\n")
    for query in queries:
        result = system.query(query, verbose=False)
        print(f"❓ {query}")
        print(f"💡 {result['response'][:250]}...\n")
    
    stats = system.get_statistics()
    print(f"[3] Medical Knowledge Base: {stats['total_entities']} entities, {stats['total_relationships']} relationships")
    
    system.export_graph("data/medical/disease_network.json")
    print("\n✓ Medical knowledge base complete!")
    return system


def enterprise_document_search():
    """Enterprise Document Search - Multi-document reasoning"""
    print("\n" + "="*70)
    print("EXAMPLE 4: Enterprise Document Search")
    print("="*70 + "\n")
    
    system = KGRAGSystem()
    
    # Enterprise documents
    company_docs = {
        "q1_report.txt": """
        Q1 2024 Financial Report - TechCorp Inc.
        
        Revenue: $150M (↑15% YoY)
        Operating Income: $45M (↑20% YoY)
        Net Income: $32M (↑18% YoY)
        
        Key Highlights:
        - Launched new AI product line generating $12M revenue
        - Expanded to European market with 3 new offices
        - Hired 250 new employees across engineering and sales
        - R&D investment increased 25% to $30M
        
        Challenges:
        - Supply chain disruptions affected hardware delivery
        - Increased competition in cloud services segment
        
        Outlook: Expect 20% revenue growth in Q2 driven by AI products
        """,
        
        "product_roadmap.txt": """
        2024 Product Roadmap - AI Division
        
        Q1: Launch AI Assistant v2.0 with enhanced NLP capabilities
        Q2: Release AI Analytics Platform for enterprise customers
        Q3: Introduce AI-powered code generation tool
        Q4: Launch multimodal AI platform integrating vision and language
        
        Key Technologies:
        - Transformer-based architecture
        - Knowledge graph integration
        - Retrieval-augmented generation (RAG)
        - Fine-tuning on domain-specific data
        
        Target Markets: Healthcare, Finance, Legal, Education
        
        Partnerships: Collaborate with CloudProvider Inc. for infrastructure
        """,
        
        "team_directory.txt": """
        Leadership Team - TechCorp Inc.
        
        Jane Smith - CEO
        - Background: Former VP at BigTech Co.
        - Focus: Overall strategy and investor relations
        
        John Doe - CTO
        - Background: Ph.D. in AI from Stanford
        - Focus: Technology vision and R&D direction
        
        Sarah Johnson - VP of Engineering
        - Background: Led ML team at SearchCorp
        - Focus: Product development and engineering teams
        - Reports to: CTO
        - Team Size: 300 engineers
        
        Mike Williams - VP of Sales
        - Background: 15 years in enterprise software sales
        - Focus: Revenue growth and customer acquisition
        - Reports to: CEO
        - Team Size: 150 sales reps
        """
    }
    
    # Process documents
    os.makedirs("data/enterprise", exist_ok=True)
    paths = []
    for name, content in company_docs.items():
        path = f"data/enterprise/{name}"
        with open(path, 'w') as f:
            f.write(content)
        paths.append(path)
    
    print("[1] Indexing enterprise documents...")
    start = time.time()
    system.add_documents(paths)
    print(f"   ⏱ Indexed in {time.time()-start:.2f}s")
    
    # Enterprise queries
    queries = [
        "What was our Q1 revenue and who is responsible for sales?",
        "What AI technologies are we using in our product roadmap?",
        "How does our R&D investment relate to our product strategy?",
        "What markets are we targeting with our AI products?",
        "Who leads the engineering team and what's their background?"
    ]
    
    print("\n[2] Enterprise search queries...\n")
    for i, query in enumerate(queries, 1):
        start = time.time()
        result = system.query(query, verbose=False)
        elapsed = time.time() - start
        
        print(f"{i}. {query}")
        print(f"   {result['response'][:200]}...")
        print(f"   ⏱ {elapsed:.2f}s | 🔍 {len(result['entities'])} entities\n")
    
    stats = system.get_statistics()
    print(f"[3] Enterprise Knowledge Graph: {stats['total_entities']} entities, {stats['total_relationships']} relationships")
    
    print("\n✓ Enterprise search complete!")
    return system


def comparative_analysis():
    """Compare RAG approaches and performance"""
    print("\n" + "="*70)
    print("EXAMPLE 5: Comparative Analysis - Vector vs KG-Enhanced RAG")
    print("="*70 + "\n")
    
    # Test document
    test_doc = """
    Machine learning is a subset of artificial intelligence. Deep learning
    is a subset of machine learning that uses neural networks with multiple
    layers. Natural language processing applies machine learning to understand
    human language. Computer vision uses deep learning for image recognition.
    Reinforcement learning trains agents through trial and error. Knowledge
    graphs provide structured representations enabling better reasoning.
    """
    
    with open("test_comparison.txt", "w") as f:
        f.write(test_doc)
    
    print("[1] Testing KG-Enhanced RAG...")
    system = KGRAGSystem()
    system.add_documents(["test_comparison.txt"])
    
    test_queries = [
        "What is the relationship between AI and machine learning?",
        "How does deep learning relate to neural networks?",
        "What are knowledge graphs used for?"
    ]
    
    print("\n[2] Running performance comparison...\n")
    for query in test_queries:
        start = time.time()
        result = system.query(query, verbose=False)
        elapsed = time.time() - start
        
        print(f"Q: {query}")
        print(f"A: {result['response'][:150]}...")
        print(f"⏱ Time: {elapsed:.2f}s | 📊 Entities: {len(result['entities'])}\n")
    
    stats = system.get_statistics()
    print(f"[3] System Metrics:")
    print(f"   • Entities: {stats['total_entities']}")
    print(f"   • Relationships: {stats['total_relationships']}")
    print(f"   • Graph density: {stats['graph_density']:.4f}")
    
    os.remove("test_comparison.txt")
    print("\n✓ Comparative analysis complete!")
    return system


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    examples = {
        '1': ('Academic Research Assistant', academic_research_assistant),
        '2': ('Legal Document Analysis', legal_document_analyzer),
        '3': ('Medical Knowledge Base', medical_knowledge_base),
        '4': ('Enterprise Document Search', enterprise_document_search),
        '5': ('Comparative Analysis', comparative_analysis),
    }
    
    print("\n" + "="*70)
    print("KG-RAG ADVANCED EXAMPLES")
    print("="*70)
    print("\nAvailable examples:")
    for key, (name, _) in examples.items():
        print(f"  {key}. {name}")
    print("  0. Run all examples")
    print("="*70)
    
    choice = input("\nSelect example (0-5): ").strip()
    
    if choice == '0':
        for key, (name, func) in examples.items():
            print(f"\n\nRunning Example {key}: {name}")
            func()
            input("\nPress Enter to continue...")
    elif choice in examples:
        name, func = examples[choice]
        print(f"\nRunning: {name}")
        func()
    else:
        print("Invalid choice!")
    
    print("\n" + "="*70)
    print("EXAMPLES COMPLETE!")
    print("="*70)
    print("""
📚 Next Steps:
  1. Adapt examples for your use case
  2. Add your own documents
  3. Customize entity extraction
  4. Tune graph parameters
  5. Deploy to production

✨ Happy building!
""")