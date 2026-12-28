from mcp.server.mcpserver import MCPServer
from search import search
from config import NO_ANSWER, THRESHOLD


mcp = MCPServer("notes")

MAX_K = 5
MIN_K = 1


@mcp.tool()
def search_notes(query: str, k: int = 5) -> str:
    """поиск по личным заметкам на тему ROS2, навигация, SLAM, локализация, сенсоры. Запрос писать по-русски.
    Если вернётся «ничего не нашлось» не повторять тот же запрос и не придумывать содержимое заметок, а сообщить пользователю, что в заметках этого нет"""

    result = search(query, min(MAX_K, max(k, MIN_K)))

    if not result or result[0][0] < THRESHOLD:
        return NO_ANSWER
    answer = ""
    for i, (_, source, text) in enumerate(result, start=1):
        answer += f"Source #{i}. "
        answer += source
        answer += "\n"
        answer += text
        answer += "\n\n"
    return answer


if __name__ == "__main__":
    mcp.run()
