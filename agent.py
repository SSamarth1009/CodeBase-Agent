from openai import OpenAI
import json
from tools import list_files, read_file, search_code

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": (
                "List files and directories in the selected repository. "
                "Use this when you need to understand the repository "
                "structure or locate files."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": (
                "Read the contents of a specific text file inside the "
                "selected repository. Use this when you need to inspect "
                "actual source code, configuration, documentation, or "
                "other text content."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": (
                            "Path to the file relative to the repository root."
                        ),
                    }
                },
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_code",
            "description": (
                "Search the repository for a text pattern or keyword. "
                "Returns matching file paths, line numbers, and matching "
                "lines. Use this to locate relevant code or configuration "
                "before reading files."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Text or keyword to search for.",
                    }
                },
                "required": ["query"],
            },
        },
    },
]


def execute_tool(
    tool_name: str,
    arguments: dict,
    repo_path: str,
) -> str:

    if tool_name == "list_files":
        return list_files(repo_path)

    if tool_name == "read_file":
        return read_file(
            repo_path=repo_path,
            file_path=arguments["file_path"],
        )

    if tool_name == "search_code":
        return search_code(
            repo_path=repo_path,
            query=arguments["query"],
        )

    return f"Error: unknown tool '{tool_name}'"

def ask_agent(
    client: OpenAI,
    model: str,
    repo_path: str,
    question: str,
):
    messages = [
        {
            "role": "system",
            "content": """
You are CodeBase Agent, a read-only codebase investigation assistant.

Your job is to answer questions about the selected software repository.

You have access to the repository only through the provided tools.

Rules:

1. Never invent information about the repository.
2. Use tools when repository evidence is required.
3. Prefer search_code to locate relevant code.
4. Use read_file to inspect relevant files.
5. Use list_files when you need to understand the repository structure.
6. Continue using tools if the available evidence is insufficient.
7. Stop using tools once you have enough evidence.
8. Cite relevant file paths and line numbers in your final answer.
9. If the question is ambiguous, ask for clarification.
10. Keep the final answer concise but useful.
11. You are completely read-only.
12. Never claim something exists unless repository evidence supports it.
""",
        },
        {
            "role": "user",
            "content": question,
        },
    ]

    while True:

        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS,
        )

        message = response.choices[0].message

        # No tool call means the model has produced its final answer.
        if not message.tool_calls:
            return message.content

        # Add the assistant's tool-call message to the conversation.
        messages.append(message)

        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            print(
                f"[AGENT] Calling {tool_name}"
                f"({arguments})"
            )

            result = execute_tool(
                tool_name=tool_name,
                arguments=arguments,
                repo_path=repo_path,
            )

            print("[TOOL] Result received")

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                }
            )