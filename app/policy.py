import yaml


class Policy:
    def __init__(self, data: dict):
        self.entities = data.get("entities", {})
        inj = data.get("injection", {})
        self.block_threshold = float(inj.get("block_threshold", 0.90))
        self.flag_threshold = float(inj.get("flag_threshold", 0.60))

    def action_for(self, etype: str) -> str:
        return self.entities.get(etype, "mask")      # unknown types: safest default


def load_policy(path: str = "configs/policy.yaml") -> Policy:
    with open(path, encoding="utf-8") as f:
        return Policy(yaml.safe_load(f) or {})