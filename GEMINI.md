# GEMINI.md

## Project Overview

This project provides a practical and conceptual introduction to Retrieval-Augmented Generation (RAG) and Model Context Protocol (MCP). It is a Python-based project that explores the fundamentals of building and managing context for Large Language Models (LLMs).

The project is structured around a series of documents and example implementations that guide the user from basic concepts to more advanced techniques. The core idea is to treat the model's context as a first-class citizen, with explicit mechanisms for controlling what information is provided to the model.

### Key Technologies

*   **Python:** The primary language for the example implementations.
*   **OpenAI:** The project uses the OpenAI API for its LLM, as indicated by the `openai` dependency in `pyproject.toml`.
*   **dotenv:** Used for managing environment variables, likely for API keys and other configuration.

### Architecture

The project is organized into the following main directories:

*   **`docs/`:** Contains the conceptual documentation, including a book-like series of chapters that explain the "why" behind RAG and MCP.
*   **`examples/`:** Provides practical Python scripts that demonstrate the concepts discussed in the documentation. These scripts show a progression from naive to more sophisticated RAG implementations.
*   **`knowledge_base/`:** A directory for storing the text files that are used as the source of information for the RAG systems.
*   **`scripts/`:** Intended for shell scripts to automate tasks like running examples or linting. (Currently, the scripts are empty placeholders).
*   **`tools/`:** Intended for development and debugging tools. (Currently, the tools are empty placeholders).

## Building and Running

### Setup

1.  **Install Dependencies:** The project's dependencies are listed in `pyproject.toml`. You can install them using a package manager like `pip` or `uv`:
    ```bash
    pip install -r requirements.txt 
    # or
    uv pip install -r requirements.txt 
    ```
2.  **Environment Variables:** The project uses the `python-dotenv` library, which means it loads environment variables from a `.env` file. You will need to create a `.env` file in the project's root directory and add your OpenAI API key:
    ```
    OPENAI_API_KEY="your-api-key-here"
    ```

### Running the Examples

The example scripts in the `examples/` directory can be run from the command line. For instance, to run the `naive_rag.py` example:

```bash
python examples/chapter_02/naive_rag.py --query "your question here"
```

You can also adjust the chunk size and other parameters as command-line arguments.

## Development Conventions

*   **Clear, Phased Implementations:** The example scripts are structured in clear "phases" (e.g., Ingestion, Retrieval, Generation), which makes them easy to understand and follow.
*   **Descriptive Naming:** The code uses descriptive variable and function names (e.g., `chunk_size`, `retrieved_chunks`, `normalize`).
*   **Command-Line Interfaces:** The scripts use Python's `argparse` module to provide a command-line interface, making them easy to run and experiment with.
*   **Progressive Enhancement:** The examples show a clear progression from a "naive" implementation to an "improved" one, which is a good practice for teaching and learning.
*   **Placeholder Files:** The project contains several empty files (e.g., `README.md`, `scripts/run_example.sh`, `tools/dump_prompt.py`). This suggests that the project is still under development. When contributing, it would be beneficial to fill in these missing pieces.
