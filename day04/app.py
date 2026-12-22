from __future__ import annotations

import argparse
import logging
import sys
from typing import List


def build_parser() -> argparse.ArgumentParser:
    """Day04のCLI引数を定義します（ユーザー入力テキスト）。"""
    p = argparse.ArgumentParser(prog="day04")
    p.add_argument("--text", required=True)
    return p


def _validate_args(args: argparse.Namespace) -> None:
    """引数の簡易バリデーションを行います（入力不備は exit code=2）。"""
    if not args.text:
        raise ValueError("--text is required")


def run_chain(text: str) -> str:
    """LangChain + Tool calling を使って回答（文字列）を返します。

    この関数を実装すると、`python -m day04.app --text ...` が動くようになります。

    要件（READMEの受け入れ基準）：
    - `today` または `add` のツールを1つ実装し、LLMから1回以上呼び出す
    - ツール引数のバリデーションを入れる（不正なら実行しない）
    - ツール失敗時は安全に失敗する（例外でOK。mainがexit code=1にする）

    ヒント：
    - まずはツールをPython関数として作り、ログで「呼ばれた」ことを確認
    - 次にLLM側のプロンプトで「必要ならツールを使う」よう誘導
    """
    import os
    from dotenv import load_dotenv
    from langchain_aws import ChatBedrockConverse
    from langchain_core.tools import tool
    from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

    load_dotenv()

    region = os.getenv("AWS_REGION")
    model_id = os.getenv("BEDROCK_MODEL_ID")

    if not region or not model_id:
        raise ValueError("AWS_REGION and BEDROCK_MODEL_ID are required")

    @tool
    def add(a: int, b: int) -> int:
        """2つの整数を足し合わせる。"""
        logging.info("Tool called: add")
        return a + b

    model = ChatBedrockConverse(
        model=model_id,
        region_name=region,
        temperature=0.2,
        max_tokens=512,
    )

    chain = model.bind_tools([add])

    messages = [
        SystemMessage(
            content=(
                "整数の足し算には必ずaddツールを使用してください。"
                "整数以外を勝手に整数へ変換しないでください。"
                "ツールの実行結果を受け取ったら、日本語で最終回答してください。"
                "タグ、思考過程、前置き、Marlkdownは出力しないてください。"
            )
        ),
        HumanMessage(content=text),
    ]

    response = chain.invoke(messages)

    if response.invalid_tool_calls or len(response.tool_calls) != 1:
        raise ValueError("Exactly one valid tool call is required")

    tool_call = response.tool_calls[0]

    if tool_call["name"] != "add":
        raise ValueError("Tool is not allowed")

    args = tool_call["args"]

    if not isinstance(args, dict) or set(args) != {"a", "b"}:
        raise ValueError("Tool requires arguments a and b")

    if type(args["a"]) is not int or type(args["b"]) is not int:
        raise ValueError("Tool arguments must be integers")

    if not tool_call.get("id"):
        raise ValueError("Tool call ID is required")

    result = add.invoke(args)

    messages.append(response)
    messages.append(
        ToolMessage(
            content=str(result),
            tool_call_id=tool_call["id"],
        )
    )

    final_response = chain.invoke(messages)

    if final_response.tool_calls or final_response.invalid_tool_calls:
        raise ValueError("Unexpected additional tool call")

    answer = final_response.text().strip()

    for tag in ("answer", "response"):
        if answer.startswith(f"<{tag}>") and answer.endswith(f"</{tag}>"):
            answer = answer.removeprefix(f"<{tag}>").removesuffix(f"</{tag}>").strip()
            break
    
    return answer


def main(argv: List[str] | None = None) -> int:
    """CLIのエントリポイントです。

    受講者は `run_chain()` の実装に集中し、ここは原則編集しません。
    """
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        _validate_args(args)
    except Exception as e:
        logging.error(str(e))
        print(str(e), file=sys.stderr)
        return 2

    try:
        out = run_chain(args.text)
        print(out)
        return 0
    except NotImplementedError as e:
        logging.error(str(e))
        print(str(e), file=sys.stderr)
        return 1
    except Exception as e:
        logging.error("%s", e)
        print(str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
