# File: src/algorithms/eclat.py

import time
from itertools import combinations

def run_eclat(dataset: list, min_support: float, min_confidence: float):
    """
    Run the Eclat algorithm and generate rules.
    :param dataset: A list of frozensets (cleaned transactions)
    :param min_support: Minimum support threshold (0.0 to 1.0)
    :param min_confidence: Minimum confidence threshold (0.0 to 1.0)
    :return: A dictionary with performance metrics and a list of rules.
    """
    start_time = time.time()

    # Eclat needs the vertical format (TID-sets)
    tid_sets, num_transactions = _load_transactions_vertical(dataset)

    frequent_itemsets, support_data = _eclat(tid_sets, num_transactions, min_support)

    # We re-use the same rule generation logic from Apriori's helper
    rules = _generate_rules(frequent_itemsets, support_data, min_confidence)

    end_time = time.time()
    execution_time_ms = (end_time - start_time) * 1000

    performance = {
        "runtime_ms": execution_time_ms,
        "rules_generated": len(rules)
    }

    return performance, rules

def _load_transactions_vertical(dataset: list) -> (dict, int):
    """
    Converts horizontal dataset (list of frozensets) to vertical (TID-set dict).
    """
    tid_sets = {}
    num_transactions = 0
    for tid, transaction in enumerate(dataset):
        num_transactions += 1
        for item in transaction:
            if item not in tid_sets:
                tid_sets[item] = set()
            tid_sets[item].add(tid)

    # Convert sets to frozensets for hashing
    for item, tids in tid_sets.items():
        tid_sets[item] = frozenset(tids)

    return tid_sets, num_transactions

def _eclat(tid_sets: dict, num_transactions: int, min_support: float) -> (set, dict):
    """
    Runs the Eclat algorithm and returns frequent itemsets and support data.
    """
    min_support_count = min_support * num_transactions
    all_frequent_itemsets_counts = {}

    frequent_1_itemsets = {}
    for item, tids in tid_sets.items():
        if len(tids) >= min_support_count:
            frequent_1_itemsets[item] = tids

    _eclat_recursive(frozenset(), frequent_1_itemsets, min_support_count, all_frequent_itemsets_counts)

    support_data = {}
    frequent_itemsets_set = set()

    for itemset, count in all_frequent_itemsets_counts.items():
        support = count / float(num_transactions)
        support_data[itemset] = support
        frequent_itemsets_set.add(itemset)

    return frequent_itemsets_set, support_data

def _eclat_recursive(prefix: frozenset, items: dict, min_support_count: int, all_frequent_itemsets: dict):
    """
    Recursive depth-first search for the Eclat algorithm.
    """
    sorted_items = sorted(items.items(), key=lambda x: len(x[1]), reverse=True)

    for i, (item, tid_set) in enumerate(sorted_items):
        current_itemset = prefix.union(frozenset([item]))
        support_count = len(tid_set)
        all_frequent_itemsets[current_itemset] = support_count

        suffix_items = {}
        for j in range(i + 1, len(sorted_items)):
            next_item, next_tid_set = sorted_items[j]
            new_tid_set = tid_set.intersection(next_tid_set) # Efficient intersection

            if len(new_tid_set) >= min_support_count:
                suffix_items[next_item] = new_tid_set

        if suffix_items:
            _eclat_recursive(current_itemset, suffix_items, min_support_count, all_frequent_itemsets)

def _generate_rules(frequent_itemsets: set, support_data: dict, min_confidence: float) -> list:
    """
    Generate association rules from frequent itemsets.
    (This function is identical to the one used in Apriori's helper)
    """
    rules = []
    for itemset in frequent_itemsets:
        if len(itemset) > 1:
            for i in range(1, len(itemset)):
                for antecedent in combinations(itemset, i):
                    antecedent_fs = frozenset(antecedent)
                    consequent_fs = itemset - antecedent_fs

                    if antecedent_fs in support_data and itemset in support_data:
                        if support_data[antecedent_fs] > 0:
                            confidence = support_data[itemset] / support_data[antecedent_fs]
                            if confidence >= min_confidence:
                                support = support_data[itemset]
                                ant_str = ','.join(sorted(antecedent_fs))
                                con_str = ','.join(sorted(consequent_fs))
                                rules.append((ant_str, con_str, confidence, support))
    return rules