from ingest import chunk_garbage, chunk_md, clean_text, THRESHOLD
import pathlib


VAULT = pathlib.Path("/home/user/Documents/Obsidian Vault")


for f in VAULT.rglob("*.md"):
    chunks = chunk_md(f.read_text(encoding="utf-8"))
    for c in chunks:
        if chunk_garbage(c, THRESHOLD):
            print(f.name,len(clean_text(c)), c[:80].replace("\n", " "))
