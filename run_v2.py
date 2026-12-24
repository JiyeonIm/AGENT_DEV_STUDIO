import os

from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().with_name(".env"), encoding="utf-8-sig")

from agent_v2 import answer_question, build_agent


def main():
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("프로젝트 폴더의 .env에 OPENAI_API_KEY를 입력하세요.")
    runner, model, reviewer = build_agent()
    print("한 줄씩 독립 실행합니다. 빈 줄을 입력하면 종료합니다.")
    while (question := input("요청> ").strip()):
        try:
            answer, results = answer_question(question, runner, model, reviewer)
            print(answer)
            for item in results:
                print(f"[도구] {item['tool']} {item['content']}")
        except (RuntimeError, ValueError) as error:
            print(f"실행을 마치지 못했습니다. 도구가 이미 실행됐을 수 있으니 저장 상태를 확인하세요. ({error})")


if __name__ == "__main__":
    main()
