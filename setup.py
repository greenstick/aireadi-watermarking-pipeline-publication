import setuptools

with open("README.md", "r", encoding="utf-8") as md:
    long_description = md.read()

setuptools.setup(
    name="wm_pipeline",
    version="0.2.0",
    author="Erik Benton",
    author_email="benton@ohsu.edu",
    description="Pipeline for watermarking dataset files for AI-READI",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/AI-READI/watermark-pipeline/",
    project_urls={
        "Bug Tracker": "https://github.com/AI-READI/watermark-pipeline/issues"
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
    ],
    include_package_data=True,
    install_requires=[
        "alembic_utils" "alembic-postgresql-enum",
        "alembic",
        "azure-communication-email",
        "azure-identity",
        "azure-mgmt-storage",
        "azure-storage-blob",
        "psycopg2-binary==2.9.10",
        "pytest",
        "python-dotenv",
        "watermarking @ git+https://github.com/AI-READI/watermark-library@v1.2.2-year-3",
    ],
    package_dir={"": "src"},
    packages=setuptools.find_packages(where="src"),
    python_requires=">=3.13",
)
