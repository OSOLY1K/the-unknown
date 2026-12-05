"""A small Korean ELIZA-style chatbot with user-taught responses."""

import json
import random
import sys
from pathlib import Path
from typing import Dict, Optional


class ElizaBot:
    def __init__(self, memory_file: Optional[Path] = None) -> None:
        self.memory_file = memory_file or Path(__file__).with_name("eliza_memory.json")
        self.learned_responses = self._load_memory()

    def _load_memory(self) -> Dict[str, str]:
        if not self.memory_file.exists():
            return {}

        data = json.loads(self.memory_file.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not all(
            isinstance(question, str) and isinstance(answer, str)
            for question, answer in data.items()
        ):
            raise ValueError(f"잘못된 학습 데이터 형식입니다: {self.memory_file}")
        return data

    @staticmethod
    def _normalize(text: str) -> str:
        return " ".join(text.strip().casefold().split())

    def learn(self, question: str, answer: str) -> None:
        question = self._normalize(question)
        answer = answer.strip()
        if not question or not answer:
            raise ValueError("질문과 답변을 모두 입력해야 합니다.")

        self.learned_responses[question] = answer
        self.memory_file.write_text(
            json.dumps(self.learned_responses, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def reply(self, message: str) -> str:
        text = message.strip()
        if not text:
            return "조금 더 이야기해 주세요."

        learned = self.learned_responses.get(self._normalize(text))
        if learned:
            return learned

        lowered = text.casefold()
        if any(word in lowered for word in ("안녕", "반가")):
            return "안녕하세요. 오늘은 어떤 이야기를 나누고 싶나요?"
        if any(word in lowered for word in ("슬퍼", "힘들", "속상")):
            return "그런 기분이 드는 이유를 조금 더 이야기해 주실래요?"
        if any(word in lowered for word in ("행복", "기뻐", "좋아")):
            return "좋은 일이 있었나 봐요. 무엇이 기분 좋게 했나요?"
        if "가족" in lowered or "친구" in lowered:
            return "그 사람과의 관계가 당신에게 어떤 의미인지 궁금해요."
        if text.endswith("?") or any(word in lowered for word in ("왜", "무엇", "어떻게")):
            return "그 질문에 대해 당신은 어떻게 생각하나요?"
        if text.startswith(("나는 ", "난 ", "제가 ")):
            thought = text.split(" ", 1)[1].rstrip(".!?。")
            return f"'{thought}'라고 느끼는 이유는 무엇인가요?"

        return random.choice(
            (
                "그 이야기를 조금 더 들려주세요.",
                "그 말에 대해 더 생각해 볼 수 있을까요?",
                "그럴 때 어떤 기분이 드나요?",
            )
        )


def print_help() -> None:
    print("명령어:")
    print("  학습: 질문 => 답변   새 질문과 답변을 가르칩니다.")
    print("  /기억                지금까지 배운 질문을 확인합니다.")
    print("  /도움말              명령어를 확인합니다.")
    print("  /끝                  대화를 마칩니다.")


def configure_console_encoding() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def main() -> None:
    configure_console_encoding()
    bot = ElizaBot()
    print("ELIZA: 안녕하세요! 저는 대화를 나누며 답변을 배울 수 있어요.")
    print_help()

    while True:
        try:
            message = input("나: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nELIZA: 대화를 나눠 줘서 고마워요. 안녕히 가세요!")
            break

        if message == "/끝":
            print("ELIZA: 대화를 나눠 줘서 고마워요. 안녕히 가세요!")
            break
        if message == "/도움말":
            print_help()
            continue
        if message == "/기억":
            if bot.learned_responses:
                print("ELIZA: 제가 배운 질문:")
                for question in bot.learned_responses:
                    print(f"  - {question}")
            else:
                print("ELIZA: 아직 배운 질문이 없어요.")
            continue
        if message.startswith("학습:"):
            pair = message[len("학습:") :].strip()
            if "=>" not in pair:
                print("ELIZA: '학습: 질문 => 답변' 형식으로 입력해 주세요.")
                continue
            question, answer = pair.split("=>", 1)
            try:
                bot.learn(question, answer)
            except ValueError as error:
                print(f"ELIZA: {error}")
                continue
            print("ELIZA: 배웠어요! 다음에도 이 질문에 같은 답변을 할게요.")
            continue

        print(f"ELIZA: {bot.reply(message)}")


if __name__ == "__main__":
    main()