"""
Knowledge Graph-Enhanced RAG System
Complete Production Implementation
Save as: kg-rag-system/src/main.py
"""

import os
import json
import spacy
import networkx as nx
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from pypdf import PdfReader
import docx
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain_community.llms import Ollama
from typing import List, Dict

class EntityExtractor:
    def __init__(self, model_name: str = "en_core_web_sm"):
        try:
            self.nlp = spacy.load(model_name)
        except:
            os.system(f"python -m spacy download {model_name}")
            self.nlp = spacy.load(model_name)
    
    def extract_entities(self, text: str) -> List[Dict]:
        doc = self.nlp(text)
        entities = []
        for ent in doc.ents:
            entities.append({
                'text': ent.text,
                'type': ent.label_,
                'start': ent.start_char,
                'end': ent.end_char,
                'confidence': 0.85
            })
        for chunk in doc.noun_chunks:
            if len(chunk.text.split()) > 1:
                entities.append({
                    'text': chunk.text,
                    'type': 'CONCEPT',
                    'start': chunk.start_char,
                    'end': chunk.end_char,
                    'confidence': 0.70
                })
        return entities
    
    def extract_relationships(self, text: str) -> List[Dict]:
        doc = self.nlp(text)
        relationships = []
        for sent in doc.sents:
            entities = [(ent.text, ent.label_, ent.root) for ent in sent.ents]
            for i, (ent1, type1, root1) in enumerate(entities):
                for ent2, type2, root2 in entities[i+1:]:
                    path = self._find_dependency_path(root1, root2)
                    if path:
                        relation = self._extract_relation_from_path(path)
                        relationships.append({
                            'source': ent1,
                            'target': ent2,
                            'relation': relation,
                            'confidence': 0.75
                        })
        return relationships
    
    def _find_dependency_path(self, token1, token2):
        if token1.head == token2 or token2.head == token1:
            return [token1, token2]
        return None
    
    def _extract_relation_from_path(self, path):
        if len(path) >= 2:
            return path[0].dep_ if path[0].dep_ != 'ROOT' else 'RELATED_TO'
        return 'RELATED_TO'


class KnowledgeGraph:
    def __init__(self):
        self.graph = nx.MultiDiGraph()
        self.entity_embeddings = {}
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def add_entity(self, entity: str, entity_type: str, properties: Dict = None):
        if not self.graph.has_node(entity):
            node_attrs = {
                'type': entity_type,
                'properties': properties or {}
            }
            self.graph.add_node(entity, **node_attrs)
            self.entity_embeddings[entity] = self.embedding_model.encode(entity)
    
    def add_relationship(self, source: str, target: str, relation: str, properties: Dict = None):
        edge_attrs = {
            'relation': relation,
            'properties': properties or {}
        }
        self.graph.add_edge(source, target, **edge_attrs)
    
    def build_from_entities(self, entities: List[Dict], relationships: List[Dict]):
        for entity in entities:
            self.add_entity(
                entity['text'],
                entity['type'],
                {'confidence': entity['confidence']}
            )
        for rel in relationships:
            self.add_relationship(
                rel['source'],
                rel['target'],
                rel['relation'],
                {'confidence': rel['confidence']}
            )
    
    def get_neighbors(self, entity: str, max_hops: int = 2) -> List[str]:
        if entity not in self.graph:
            return []
        neighbors = set()
        current_level = {entity}
        for _ in range(max_hops):
            next_level = set()
            for node in current_level:
                next_level.update(self.graph.successors(node))
                next_level.update(self.graph.predecessors(node))
            neighbors.update(next_level)
            current_level = next_level
        return list(neighbors - {entity})
    
    def find_path(self, source: str, target: str) -> List[str]:
        try:
            return nx.shortest_path(self.graph.to_undirected(), source, target)
        except nx.NetworkXNoPath:
            return []
    
    def get_subgraph(self, entities: List[str], context_hops: int = 1) -> nx.Graph:
        nodes = set(entities)
        for entity in entities:
            nodes.update(self.get_neighbors(entity, context_hops))
        return self.graph.subgraph(nodes)
    
    def export_for_visualization(self) -> Dict:
        nodes = [
            {
                'id': node,
                'label': node[:30],
                'type': self.graph.nodes[node].get('type', 'UNKNOWN')
            }
            for node in self.graph.nodes()
        ]
        edges = [
            {
                'source': u,
                'target': v,
                'relation': data.get('relation', 'RELATED_TO')
            }
            for u, v, data in self.graph.edges(data=True)
        ]
        return {'nodes': nodes, 'edges': edges}


class VectorStore:
    def __init__(self, collection_name: str = "kg_rag_docs"):
        self.client = chromadb.Client(Settings(
            anonymized_telemetry=False,
            allow_reset=True
        ))
        try:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        except:
            self.collection = self.client.get_collection(name=collection_name)
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def add_documents(self, documents: List[Document], metadata: List[Dict] = None):
        texts = [doc.page_content for doc in documents]
        embeddings = self.embedding_model.encode(texts).tolist()
        ids = [f"doc_{i}" for i in range(len(documents))]
        metadatas = metadata or [doc.metadata for doc in documents]
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
    
    def similarity_search(self, query: str, k: int = 5) -> List[Dict]:
        query_embedding = self.embedding_model.encode(query).tolist()
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k
        )
        return [
            {
                'document': doc,
                'metadata': meta,
                'distance': dist
            }
            for doc, meta, dist in zip(
                results['documents'][0],
                results['metadatas'][0],
                results['distances'][0]
            )
        ]


class HybridRetriever:
    def __init__(self, vector_store: VectorStore, knowledge_graph: KnowledgeGraph):
        self.vector_store = vector_store
        self.kg = knowledge_graph
        self.entity_extractor = EntityExtractor()
    
    def retrieve(self, query: str, k: int = 5, graph_hops: int = 2) -> Dict:
        query_entities = self.entity_extractor.extract_entities(query)
        entity_texts = [e['text'] for e in query_entities]
        vector_results = self.vector_store.similarity_search(query, k=k)
        graph_context = []
        for entity in entity_texts:
            if entity in self.kg.graph:
                neighbors = self.kg.get_neighbors(entity, max_hops=graph_hops)
                graph_context.extend(neighbors)
        relevant_entities = entity_texts + graph_context[:10]
        subgraph = self.kg.get_subgraph(relevant_entities, context_hops=1)
        return {
            'query_entities': query_entities,
            'vector_results': vector_results,
            'graph_entities': list(set(graph_context)),
            'subgraph': subgraph,
            'subgraph_data': self._subgraph_to_dict(subgraph)
        }
    
    def _subgraph_to_dict(self, subgraph: nx.Graph) -> Dict:
        nodes = [{'id': n, 'type': subgraph.nodes[n].get('type', 'UNKNOWN')} 
                 for n in subgraph.nodes()]
        edges = [{'source': u, 'target': v, 'relation': d.get('relation', 'RELATED_TO')} 
                 for u, v, d in subgraph.edges(data=True)]
        return {'nodes': nodes, 'edges': edges}


class OllamaRAG:
    def __init__(self, model_name: str = "llama3.2"):
        self.llm = Ollama(model=model_name, temperature=0.7)
        self.prompt_template = PromptTemplate(
            input_variables=["context", "query", "entities", "relationships"],
            template="""You are an AI assistant with access to a knowledge graph.

Context from documents:
{context}

Extracted Entities: {entities}
Graph Relationships: {relationships}

Question: {query}

Provide a comprehensive answer using both the document context and knowledge graph relationships.
Answer:"""
        )
        self.chain = LLMChain(llm=self.llm, prompt=self.prompt_template)
    
    def generate_response(self, query: str, retrieval_results: Dict) -> str:
        context = "\n\n".join([
            f"[Document {i+1}]: {r['document']}"
            for i, r in enumerate(retrieval_results['vector_results'])
        ])
        entities = ", ".join([e['text'] for e in retrieval_results['query_entities']])
        relationships = ", ".join([
            f"{edge['source']} -> {edge['relation']} -> {edge['target']}"
            for edge in retrieval_results['subgraph_data']['edges'][:10]
        ])
        response = self.chain.run(
            context=context,
            query=query,
            entities=entities,
            relationships=relationships
        )
        return response


class DocumentProcessor:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
    
    def load_pdf(self, file_path: str) -> List[Document]:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        chunks = self.text_splitter.split_text(text)
        return [Document(page_content=chunk, metadata={'source': file_path}) 
                for chunk in chunks]
    
    def load_txt(self, file_path: str) -> List[Document]:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        chunks = self.text_splitter.split_text(text)
        return [Document(page_content=chunk, metadata={'source': file_path}) 
                for chunk in chunks]
    
    def load_docx(self, file_path: str) -> List[Document]:
        doc = docx.Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        chunks = self.text_splitter.split_text(text)
        return [Document(page_content=chunk, metadata={'source': file_path}) 
                for chunk in chunks]


class KGRAGSystem:
    def __init__(self, model_name: str = "llama3.2"):
        print("Initializing KG-RAG System...")
        self.entity_extractor = EntityExtractor()
        self.knowledge_graph = KnowledgeGraph()
        self.vector_store = VectorStore()
        self.hybrid_retriever = HybridRetriever(self.vector_store, self.knowledge_graph)
        self.ollama_rag = OllamaRAG(model_name)
        self.doc_processor = DocumentProcessor()
        print("✓ System initialized successfully!")
    
    def add_documents(self, file_paths: List[str]):
        print(f"\nProcessing {len(file_paths)} documents...")
        all_documents = []
        all_entities = []
        all_relationships = []
        for file_path in file_paths:
            print(f"  Processing: {file_path}")
            if file_path.endswith('.pdf'):
                docs = self.doc_processor.load_pdf(file_path)
            elif file_path.endswith('.txt'):
                docs = self.doc_processor.load_txt(file_path)
            elif file_path.endswith('.docx'):
                docs = self.doc_processor.load_docx(file_path)
            else:
                print(f"  ⚠ Unsupported format: {file_path}")
                continue
            all_documents.extend(docs)
            for doc in docs:
                entities = self.entity_extractor.extract_entities(doc.page_content)
                relationships = self.entity_extractor.extract_relationships(doc.page_content)
                all_entities.extend(entities)
                all_relationships.extend(relationships)
        print(f"  Adding {len(all_documents)} chunks to vector store...")
        self.vector_store.add_documents(all_documents)
        print(f"  Building knowledge graph with {len(all_entities)} entities...")
        self.knowledge_graph.build_from_entities(all_entities, all_relationships)
        print(f"✓ Processed {len(file_paths)} documents successfully!")
        print(f"  - Total chunks: {len(all_documents)}")
        print(f"  - Unique entities: {len(self.knowledge_graph.graph.nodes())}")
        print(f"  - Relationships: {len(self.knowledge_graph.graph.edges())}")
    
    def query(self, question: str, verbose: bool = True) -> Dict:
        if verbose:
            print(f"\n{'='*60}")
            print(f"Query: {question}")
            print(f"{'='*60}")
        if verbose:
            print("\n[1/3] Retrieving context...")
        retrieval_results = self.hybrid_retriever.retrieve(question)
        if verbose:
            print(f"  ✓ Found {len(retrieval_results['vector_results'])} relevant documents")
            print(f"  ✓ Identified {len(retrieval_results['query_entities'])} query entities")
            print(f"  ✓ Retrieved {len(retrieval_results['graph_entities'])} related entities from graph")
        if verbose:
            print("\n[2/3] Generating response with LlaMA...")
        response = self.ollama_rag.generate_response(question, retrieval_results)
        if verbose:
            print("  ✓ Response generated")
        result = {
            'query': question,
            'response': response,
            'entities': retrieval_results['query_entities'],
            'graph_context': retrieval_results['subgraph_data'],
            'source_documents': retrieval_results['vector_results']
        }
        if verbose:
            print("\n[3/3] Complete!")
            print(f"\n{'='*60}")
            print("RESPONSE:")
            print(f"{'='*60}")
            print(response)
            print(f"{'='*60}\n")
        return result
    
    def export_graph(self, output_file: str = "knowledge_graph.json"):
        graph_data = self.knowledge_graph.export_for_visualization()
        with open(output_file, 'w') as f:
            json.dump(graph_data, f, indent=2)
        print(f"✓ Knowledge graph exported to {output_file}")
        return graph_data
    
    def get_statistics(self) -> Dict:
        return {
            'total_entities': len(self.knowledge_graph.graph.nodes()),
            'total_relationships': len(self.knowledge_graph.graph.edges()),
            'graph_density': nx.density(self.knowledge_graph.graph),
            'avg_degree': sum(dict(self.knowledge_graph.graph.degree()).values()) / 
                         len(self.knowledge_graph.graph.nodes()) if len(self.knowledge_graph.graph.nodes()) > 0 else 0
        }


if __name__ == "__main__":
    system = KGRAGSystem(model_name="llama3.2")
    with open("sample_doc1.txt", "w") as f:
        f.write("""
        Retrieval-Augmented Generation (RAG) is a technique that enhances large language models
        by retrieving relevant information from external knowledge bases. Knowledge graphs provide
        structured representation of entities and their relationships, enabling more accurate
        information retrieval. LlaMA is a family of large language models developed by Meta AI
        that can be run locally using Ollama. The integration of knowledge graphs with RAG systems
        improves context-aware responses by 15-20% compared to traditional vector-only retrieval.
        """)
    system.add_documents(["sample_doc1.txt"])
    result = system.query("How do knowledge graphs improve RAG systems?")
    graph_data = system.export_graph()
    stats = system.get_statistics()
    print("\nSystem Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    print("\n✓ KG-RAG System Demo Complete!")