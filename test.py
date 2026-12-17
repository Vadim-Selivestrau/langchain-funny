from search import search


QUESTION = [
    ("столица франции", 0),
    ("рецепт борща", 0),
    ("как сделать стол", 0),
    ("кто такой лионель месси", 0),
    ("что случилось в 1941", 0),
    ("для чего нужны плоскогубцы", 0),
    ("кто изобрёл интернет", 0),
    ("зачем нужно солнце", 0),
    ("для чего нужен colcon", 1), 
    ("чем отличается tensorrt от triton", 1), 
    ("какие есть модели управления роботом", 1), 
    ("как анализировать сообщения логов", 1), 
    ("что такое action", 1),
    ("как работает избегание препятствий", 1), 
    ("для чего нужен slam", 1),
    ("что такое lifecycle узел", 1), 
]


if __name__ == "__main__":
    k=3
    max_score_on_not_target = 0
    min_score_on_target = 1
    for question, is_target in QUESTION:
        result = search(question, k)
        print(question)
        for i, (score, source, _) in enumerate(result):
            if i == 0:
                if is_target and score < min_score_on_target:
                    min_score_on_target = score
                elif not is_target and score > max_score_on_not_target:
                    max_score_on_not_target = score
            print(source, score)
    if min_score_on_target > max_score_on_not_target:
        threshold = round((min_score_on_target + max_score_on_not_target) / 2, 3)
        print(f"размер зазора {min_score_on_target - max_score_on_not_target}, min по теме {min_score_on_target} max по посторонним {max_score_on_not_target}. Сам порог {threshold}")
    else:
        print("порога нет")