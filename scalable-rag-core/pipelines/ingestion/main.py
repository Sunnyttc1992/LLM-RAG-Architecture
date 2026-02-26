# We use Ray Data to create a lazy - execution DAG( Directed Acylic Grap)

import ray
from pipelines.ingestion.embedding.compute import BatchEmbedder
from pipelines.ingestion.indexing.qdrant import QdrantIndexer

def main(bucket_name:str,prefix:str):
    """
    Main Orchhestration Flow.
    """
    ds = ray.data.read_binary_files(
        paths=f"s3://{bucket_name}/{prefix}",
        include_paths=True
    )

    # 2. Parse & Chunk (Map Phase)
    # num_cpus=1 tells Ray to reserve 1 CPU core per parsing task
    chunked_ds = ds.map_batches(
        process_batch,
        batch_size=10, # Process 10 files at a time per worker
        num_cpus=1
    )

    # 3. FORK: Branch A - Vector Embeddings (GPU Intensive)
    # We use a Class Actor (BatchEmbedder) to maintain connection to Ray Serve
    vector_ds = chunked_ds.map_batches(
        BatchEmbedder, 
        concurrency=5, # Run 5 concurrent embedders
        num_gpus=0.2, # Each embedder needs minimal GPU access (Ray Serve handles heavy lift)
        batch_size=100 # Batch 100 chunks for vectorization
    )

    # 4. FORK: Branch B - Graph Extraction (LLM Intensive)
    # This is slower, so we might set higher concurrency or dedicate nodes
    graph_ds = chunked_ds.map_batches(
        GraphExtractor,
        concurrency=10,
        num_gpus=0.5, # Needs significant LLM inference power
        batch_size=5 
    )

    # 5. Indexing (Write to DBs)
    # Trigger execution
    vector_ds.write_datasource(QdrantIndexer())
    graph_ds.write_datasource(Neo4jIndexer())

    print("Ingestion Job Completed Successfully.")
