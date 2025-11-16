# File: src/algorithms/apriori.py

import time
from itertools import combinations

def run_apriori(dataset: list, min_support: float, min_confidence: float):
    """
    Run the Apriori algorithm and generate rules.
    :param dataset: A list of frozensets (cleaned transactions)
    :param min_support: Minimum support threshold (0.0 to 1.0)
    :param min_confidence: Minimum confidence threshold (0.0 to 1.0)
    :return: A dictionary with performance metrics and a list of rules.
    """
    start_time = time.time()

    frequent_itemsets, support_data = _apriori(dataset, min_support)
    rules = _generate_rules(frequent_itemsets, support_data, min_confidence)

    end_time = time.time()
    execution_time_ms = (end_time - start_time) * 1000

    performance = {
        "runtime_ms": execution_time_ms,
        "rules_generated": len(rules)
    }

    return performance, rules, support_data

def _apriori(dataset: list, min_support: float) -> (set, dict):
    """
    Finds all frequent itemsets.
    """
    C1 = _create_c1(dataset)
    support_data, L1 = _scan_dataset(dataset, C1, min_support)

    L = [L1]
    k = 2

    while (len(L[k - 2]) > 0):
        Ck = _apriori_gen(L[k - 2], k)
        if not Ck:
            break
        support_data_k, Lk = _scan_dataset(dataset, Ck, min_support)
        support_data.update(support_data_k)
        if len(Lk) == 0:
            break
        L.append(Lk)
        k += 1

    all_frequent_itemsets = set().union(*L)
    return all_frequent_itemsets, support_data

def _create_c1(dataset: list) -> set:
    """Create a set of candidate 1-itemsets (C1)."""
    c1 = set()
    for transaction in dataset:
        for item in transaction:
            c1.add(frozenset([item]))
    return c1

def _scan_dataset(dataset: list, candidates: set, min_support: float) -> (dict, set):
    """
    Scans the dataset to count support for candidate itemsets.
    """
    item_counts = {}
    for transaction in dataset:
        for candidate in candidates:
            if candidate.issubset(transaction):
                if candidate not in item_counts:
                    item_counts[candidate] = 0
                item_counts[candidate] += 1

    num_transactions = float(len(dataset))
    frequent_itemsets = set()
    support_data = {}

    for item, count in item_counts.items():
        support = count / num_transactions
        if support >= min_support:
            frequent_itemsets.add(item)
        support_data[item] = support

    return support_data, frequent_itemsets

def _apriori_gen(Lk_minus_1: set, k: int) -> set:
    """
    Generate candidate k-itemsets (Ck) from frequent (k-1)-itemsets (Lk-1).
    """
    Ck = set()
    list_Lk_minus_1 = list(Lk_minus_1)

    for i in range(len(list_Lk_minus_1)):
        for j in range(i + 1, len(list_Lk_minus_1)):
            L1 = list_Lk_minus_1[i]
            L2 = list_Lk_minus_1[j]

            if len(L1.union(L2)) == k: # Join step
                candidate = L1.union(L2)
                is_valid = True
                for subset in combinations(candidate, k - 1): # Prune step
                    if frozenset(subset) not in Lk_minus_1:
                        is_valid = False
                        break
                if is_valid:
                    Ck.add(candidate)

    return Ck

def _generate_rules(frequent_itemsets: set, support_data: dict, min_confidence: float) -> list:
    """
    Generate association rules from frequent itemsets.
    Returns a list of tuples: (antecedent_str, consequent_str, confidence, support)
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
                                # Store as simple strings for the UI
                                ant_str = ','.join(sorted(antecedent_fs))
                                con_str = ','.join(sorted(consequent_fs))
                                rules.append((ant_str, con_str, confidence, support))
    return rules