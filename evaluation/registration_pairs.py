"""Screen for reports citing one common registration in the same review.

A registration mention can be background. Inspect actual study flow and pooling.
"""
from collections import defaultdict


def screen(mentions, reviews):
    registrations = defaultdict(set)
    for paper, trial in mentions:
        if trial:
            registrations[paper].add(trial)
    for review, table_references in reviews:
        groups = defaultdict(set)
        for paper in table_references:
            trials = registrations.get(paper, ())
            if len(trials) == 1:
                groups[next(iter(trials))].add(paper)
        for trial, papers in sorted(groups.items()):
            if len(papers) > 1:
                yield review, trial, sorted(papers)
