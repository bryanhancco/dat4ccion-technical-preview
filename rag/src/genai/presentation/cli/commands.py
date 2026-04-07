import sys
import argparse
from src.genai.infrastructure.instances import AppBuilder

def main():
    parser = argparse.ArgumentParser(description="RAG Application CLI")
    subparsers = parser.add_subparsers(dest="command")
    
    # Ingest command
    ingest_parser = subparsers.add_parser("ingest", help="Ingest a document into the RAG memory")
    ingest_parser.add_argument("file_path", type=str, help="Path to the PDF file")
    
    # Ask command
    ask_parser = subparsers.add_parser("ask", help="Ask a question to the RAG system")
    ask_parser.add_argument("query", type=str, help="Question to ask")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
        
    # Build the app instance (Infrastructure -> Application dependencies)
    try:
        orchestrator = AppBuilder.build_rag_orchestrator()
    except Exception as e:
        print(f"Failed to build application: {e}")
        sys.exit(1)
        
    if args.command == "ingest":
        print(f"Starting ingestion process for: {args.file_path}")
        orchestrator.ingest_data(args.file_path)
        print("Ingestion completed successfully.")
        
    elif args.command == "ask":
        print(f"Querying: {args.query}")
        try:
            answer = orchestrator.run_query(args.query)
            print("\n--- Answer ---")
            print(answer.text)
            print("\n--- Sources ---")
            for i, doc in enumerate(answer.source_documents):
                source = doc.metadata.get("source", "Unknown")
                page = doc.metadata.get("page", "Unknown")
                print(f"Source {i+1}: Output File: {source}, Page: {page}")
        except Exception as e:
            print(f"Error during query execution: {e}")

if __name__ == "__main__":
    main()
