"""Source connectors. Add a class + register it to support a new system (SQL, SFTP, REST API...)."""
import csv
import json


class CSVConnector:
    def __init__(self, path): self.path = path
    def read(self):
        with open(self.path, newline="") as f:
            yield from csv.DictReader(f)


class JSONConnector:
    def __init__(self, path): self.path = path
    def read(self):
        with open(self.path) as f:
            yield from json.load(f)


CONNECTORS = {"csv": CSVConnector, "json": JSONConnector}


def get_connector(cfg):
    return CONNECTORS[cfg["type"]](cfg["path"])
