"""Setup configuration for adaptive learning platform."""

from setuptools import setup, find_packages

setup(
    name="adaptive-learning-platform",
    version="0.1.0",
    description="AI-powered personalized learning assistant",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "fastapi>=0.109.0",
        "uvicorn[standard]>=0.27.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.5.3",
        "langgraph>=0.0.20",
        "langchain>=0.1.0",
        "litellm>=1.17.9",
        "sentence-transformers>=2.3.1",
        "openai>=1.10.0",
        "qdrant-client>=1.7.3",
        "redis>=5.0.1",
        "psycopg2-binary>=2.9.9",
        "google-api-python-client>=2.115.0",
        "youtube-transcript-api>=0.6.2",
        "httpx>=0.26.0",
        "requests>=2.31.0",
    ],
)
