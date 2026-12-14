from search import search

TESTS = [
    ("чем Triton отличается от TensorRT",
     "Особенности вычислительной платформы NVIDIA Jetson (CUDA, TensorRT).md"),
    ("как добавить зависимость в colcon",
     "Система сборки colcon, зависимости и package.xml.md"),
]


def get_hitrate(k=3):
    hit = 0
    misses = []
    for query, expected in TESTS:
        sources = [source for _, source, _ in search(query, k)]
        if expected in sources:
            hit+=1
        else:
            misses.append((query,sources))
    if misses:
        print(f"failed on {misses}")
    return hit/len(TESTS)

if __name__ == "__main__":
    k=3
    print(f"hitrate@{k} {get_hitrate(k)}")