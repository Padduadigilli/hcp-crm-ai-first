import json
import os
from typing import Any, Dict, List, TypedDict

import requests
from langgraph.graph import END, StateGraph

from app.database import add_interaction, get_interaction, update_interaction


class AgentState(TypedDict, total=False):
    messages: List[Dict[str, str]]
    context: Dict[str, Any]
    tool_calls: List[Dict[str, Any]]
    response: str


def summarize_with_llm(text: str) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return f"AI summary: {text[:160]}"

    payload = {
        "model": "gemma2-9b-it",
        "messages": [
            {"role": "system", "content": "Summarize the interaction in one concise sentence."},
            {"role": "user", "content": text},
        ],
        "temperature": 0.2,
    }
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()
    except Exception:
        return f"AI summary: {text[:160]}"


def classify_intent(message: str) -> Dict[str, Any] | None:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None

    prompt = (
        "You are an AI assistant for a healthcare CRM tool used by field representatives. "
        "Classify the user's request into a JSON object with keys: action, title, hcp_name, interaction_type, notes, priority, next_step, recommendation. "
        "Only respond with valid JSON. "
        "If the user asks to log an interaction, set action to \"log_interaction\". "
        "If the user asks for a suggested next step, set action to \"recommend_next_action\". "
        "If the user asks to schedule a follow-up, set action to \"schedule_follow_up\". "
        "If the user asks to search for an HCP, set action to \"search_hcp\". "
        "Otherwise set action to \"recommend_next_action\".",
    )

    payload = {
        "model": "gemma2-9b-it",
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": message},
        ],
        "temperature": 0.0,
    }

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"].strip()
        return json.loads(content)
    except Exception:
        return None


def log_interaction(payload: Dict[str, Any]) -> Dict[str, Any]:
    interaction_id = add_interaction(
        title=payload.get("title", "Logged interaction"),
        hcp_name=payload.get("hcp_name", "Unknown HCP"),
        interaction_type=payload.get("interaction_type", "call"),
        notes=payload.get("notes", ""),
        priority=payload.get("priority", "medium"),
        source=payload.get("source", "chat"),
    )
    interaction = get_interaction(interaction_id)
    summary = summarize_with_llm(payload.get("notes", ""))
    if interaction:
        update_interaction(interaction_id, {"notes": payload.get("notes", ""), "title": payload.get("title", "Logged interaction")})
    return {
        "tool": "log_interaction",
        "interaction_id": interaction_id,
        "summary": summary,
        "interaction": interaction,
    }


def edit_interaction(payload: Dict[str, Any]) -> Dict[str, Any]:
    interaction_id = int(payload["interaction_id"])
    changes = {k: v for k, v in payload.items() if k != "interaction_id"}
    updated = update_interaction(interaction_id, changes)
    return {"tool": "edit_interaction", "interaction_id": interaction_id, "updated": updated}


def search_hcp(payload: Dict[str, Any]) -> Dict[str, Any]:
    return {"tool": "search_hcp", "hcp_name": payload.get("hcp_name", ""), "status": "found"}


def schedule_follow_up(payload: Dict[str, Any]) -> Dict[str, Any]:
    return {"tool": "schedule_follow_up", "next_step": payload.get("next_step", "Follow up next week"), "status": "queued"}


def recommend_next_action(payload: Dict[str, Any]) -> Dict[str, Any]:
    return {"tool": "recommend_next_action", "recommendation": payload.get("recommendation", "Share a follow-up deck")}


def agent_node(state: AgentState) -> AgentState:
    message = state.get("messages", [{}])[-1].get("content", "")
    intent = classify_intent(message)

    tool_calls: List[Dict[str, Any]] = []
    if intent and intent.get("action") == "log_interaction":
        payload = {
            "title": intent.get("title", "Logged interaction"),
            "hcp_name": intent.get("hcp_name", "Field HCP"),
            "interaction_type": intent.get("interaction_type", "call"),
            "notes": intent.get("notes", message),
            "priority": intent.get("priority", "medium"),
            "source": "chat",
        }
        tool_calls.append({"name": "log_interaction", "args": payload})
    elif intent and intent.get("action") == "schedule_follow_up":
        tool_calls.append({"name": "schedule_follow_up", "args": {"next_step": intent.get("next_step", "Schedule a follow-up call")}})
    elif intent and intent.get("action") == "search_hcp":
        tool_calls.append({"name": "search_hcp", "args": {"hcp_name": intent.get("hcp_name", "Dr. Patel")}})
    elif intent and intent.get("action") == "recommend_next_action":
        tool_calls.append({"name": "recommend_next_action", "args": {"recommendation": intent.get("recommendation", "Share the latest medical update")}})
    else:
        lower = message.lower()
        if "log" in lower or "record" in lower:
            payload = {
                "title": "Logged interaction",
                "hcp_name": "Representative HCP",
                "interaction_type": "call",
                "notes": message,
                "priority": "high",
                "source": "chat",
            }
            tool_calls.append({"name": "log_interaction", "args": payload})
        elif "follow" in lower:
            tool_calls.append({"name": "schedule_follow_up", "args": {"next_step": "Schedule a follow-up call"}})
        elif "hcp" in lower or "search" in lower:
            tool_calls.append({"name": "search_hcp", "args": {"hcp_name": "Dr. Patel"}})
        else:
            tool_calls.append({"name": "recommend_next_action", "args": {"recommendation": "Share the latest medical update"}})

    tool_outcomes = []
    for tool_call in tool_calls:
        name = tool_call["name"]
        args = tool_call["args"]
        if name == "log_interaction":
            tool_outcomes.append(log_interaction(args))
        elif name == "edit_interaction":
            tool_outcomes.append(edit_interaction(args))
        elif name == "search_hcp":
            tool_outcomes.append(search_hcp(args))
        elif name == "schedule_follow_up":
            tool_outcomes.append(schedule_follow_up(args))
        else:
            tool_outcomes.append(recommend_next_action(args))

    created_interactions = [out["interaction"] for out in tool_outcomes if out.get("interaction")]
    response_text = (
        "The agent processed your request and executed the relevant tool(s). "
        f"Executed tools: {', '.join([item['tool'] for item in tool_outcomes])}."
    )

    return {
        "messages": state.get("messages", []) + [{"role": "assistant", "content": response_text}],
        "context": state.get("context", {}),
        "tool_calls": tool_calls,
        "response": response_text,
        "created_interactions": created_interactions,
        "tool_outcomes": tool_outcomes,
    }


def build_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("agent", agent_node)
    workflow.set_entry_point("agent")
    workflow.add_edge("agent", END)
    return workflow.compile()


GRAPH = build_graph()


def run_agent(message: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
    state = {
        "messages": [{"role": "user", "content": message}],
        "context": context or {},
        "tool_calls": [],
    }
    output = GRAPH.invoke(state)
    return {
        "response": output.get("response", ""),
        "messages": output.get("messages", []),
        "tool_calls": output.get("tool_calls", []),
        "context": output.get("context", {}),
        "created_interactions": output.get("created_interactions", []),
        "tool_outcomes": output.get("tool_outcomes", []),
    }
