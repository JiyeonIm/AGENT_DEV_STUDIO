import os

from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().with_name(".env"), encoding="utf-8-sig")

from langchain_core.messages import HumanMessage
from langgraph.errors import GraphRecursionError

from agent import build_agent


def main():
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("프로젝트 폴더의 .env에 OPENAI_API_KEY를 입력하세요.")
    graph = build_agent()
    print("한 줄씩 독립 요청으로 실행합니다. 종료하려면 빈 줄을 입력하세요.")
    while (request := input("요청> ").strip()):
        try:
            result = graph.invoke(
                {"messages": [HumanMessage(content=request)]},
                config={"recursion_limit": 12},
            )
            print(result["messages"][-1].text)
        except GraphRecursionError:
            print("실행 반복 상한에 도달했습니다. 요청과 저장 상태를 확인하세요.")


if __name__ == "__main__":
    main()
