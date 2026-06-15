"""
DAG Runner — Task Orchestration
Executes the agent's task graph: intent classification → slot filling →
tool execution → guardrail checks → response generation.
"""

import logging
from dataclasses import dataclass, field
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    ESCALATED = "escalated"


@dataclass
class TaskNode:
    name: str
    dependencies: list[str] = field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    result: dict | None = None
    error: str = ""


class DAGRunner:
    """Executes agent tasks as a directed acyclic graph."""

    def __init__(self):
        self.nodes: dict[str, TaskNode] = {}
        self.execution_order: list[str] = []

    def add_task(self, name: str, dependencies: list[str] | None = None) -> TaskNode:
        """Add a task node to the DAG."""
        node = TaskNode(name=name, dependencies=dependencies or [])
        self.nodes[name] = node
        return node

    def build_execution_order(self) -> list[str]:
        """Topological sort to determine execution order."""
        visited = set()
        order = []

        def visit(name: str):
            if name in visited:
                return
            visited.add(name)
            node = self.nodes.get(name)
            if node:
                for dep in node.dependencies:
                    visit(dep)
            order.append(name)

        for name in self.nodes:
            visit(name)

        self.execution_order = order
        return order

    def can_execute(self, name: str) -> bool:
        """Check if all dependencies are completed."""
        node = self.nodes[name]
        return all(
            self.nodes[dep].status == TaskStatus.COMPLETED
            for dep in node.dependencies
        )

    def mark_completed(self, name: str, result: dict):
        """Mark a task as completed with its result."""
        self.nodes[name].status = TaskStatus.COMPLETED
        self.nodes[name].result = result
        logger.info("Task completed: %s", name)

    def mark_escalated(self, name: str, reason: str):
        """Mark a task as escalated (HITL triggered)."""
        self.nodes[name].status = TaskStatus.ESCALATED
        self.nodes[name].error = reason
        logger.info("Task escalated: %s — %s", name, reason)


def build_eligibility_dag() -> DAGRunner:
    """Build a standard eligibility check DAG."""
    dag = DAGRunner()
    dag.add_task("classify_intent")
    dag.add_task("collect_slots", dependencies=["classify_intent"])
    dag.add_task("validate_input", dependencies=["collect_slots"])
    dag.add_task("check_eligibility", dependencies=["validate_input"])
    dag.add_task("guardrail_check", dependencies=["check_eligibility"])
    dag.add_task("generate_response", dependencies=["guardrail_check"])
    dag.build_execution_order()
    return dag


def build_case_lookup_dag() -> DAGRunner:
    """Build a case status lookup DAG."""
    dag = DAGRunner()
    dag.add_task("classify_intent")
    dag.add_task("collect_case_id", dependencies=["classify_intent"])
    dag.add_task("authenticate", dependencies=["collect_case_id"])
    dag.add_task("lookup_status", dependencies=["authenticate"])
    dag.add_task("guardrail_check", dependencies=["lookup_status"])
    dag.add_task("generate_response", dependencies=["guardrail_check"])
    dag.build_execution_order()
    return dag
