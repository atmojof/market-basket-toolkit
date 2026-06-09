import pandas as pd
import numpy as np
import random

# Global catalog list
CATALOG = [
    "Milk", "Bread", "Butter", "Eggs", "Coffee", "Sugar", "Tea", "Cookies", 
    "Soda", "Chips", "Diapers", "Beer", "Cheese", "Yogurt", "Apples", "Bananas"
]

def generate_transaction_logs(n_transactions: int = 520) -> list:
    """
    Generates a list of transaction sets containing programmatic affinity clusters 
    to guarantee meaningful and strong association rules.
    """
    random.seed(45)
    np.random.seed(45)
    
    transactions = []
    
    for i in range(n_transactions):
        basket = set()
        
        # Decide base probability of joining a cluster
        r = random.random()
        
        if r < 0.25:
            # Cluster 1: Breakfast (Milk, Bread, Butter, Eggs)
            basket.add("Milk")
            if random.random() < 0.85:
                basket.add("Bread")
            if random.random() < 0.70:
                basket.add("Butter")
            if random.random() < 0.60:
                basket.add("Eggs")
                
        elif r < 0.45:
            # Cluster 2: Hot Beverages (Coffee, Sugar, Milk, Cookies)
            basket.add("Coffee")
            if random.random() < 0.90:
                basket.add("Sugar")
            if random.random() < 0.60:
                basket.add("Milk")
            if random.random() < 0.50:
                basket.add("Cookies")
                
        elif r < 0.65:
            # Cluster 3: Party Snacking (Beer, Chips, Soda)
            basket.add("Beer")
            if random.random() < 0.85:
                basket.add("Chips")
            if random.random() < 0.70:
                basket.add("Soda")
                
        elif r < 0.78:
            # Cluster 4: Classic Data Mining Legend (Diapers, Beer, Chips)
            basket.add("Diapers")
            if random.random() < 0.75:
                basket.add("Beer")
            if random.random() < 0.50:
                basket.add("Chips")
                
        else:
            # Cluster 5: Healthy (Apples, Bananas, Yogurt, Cheese)
            basket.add("Apples")
            if random.random() < 0.80:
                basket.add("Bananas")
            if random.random() < 0.60:
                basket.add("Yogurt")
            if random.random() < 0.45:
                basket.add("Cheese")
                
        # Add random items to simulate noise
        num_noise = random.randint(0, 2)
        noise_items = random.sample(CATALOG, num_noise)
        for item in noise_items:
            basket.add(item)
            
        # Ensure basket is not empty
        if not basket:
            basket.add(random.choice(CATALOG))
            
        transactions.append(basket)
        
    return transactions

def run_apriori(transactions: list, min_support: float) -> dict:
    """
    Fits the custom Apriori search algorithm on transactions to find frequent itemsets.
    
    Returns:
    - Dict of {frozenset: support_fraction}
    """
    n_trans = len(transactions)
    min_count = min_support * n_trans
    
    # 1. Generate frequent 1-itemsets
    item_counts = {}
    for trans in transactions:
        for item in trans:
            itemset = frozenset([item])
            item_counts[itemset] = item_counts.get(itemset, 0) + 1
            
    # Prune 1-itemsets
    frequent_itemsets = {itemset: count for itemset, count in item_counts.items() if count >= min_count}
    
    # 2. Iteratively generate candidates of size k >= 2
    current_frequent = frequent_itemsets
    k = 2
    
    while current_frequent:
        # Generate candidates by joining frequent sets of size k-1
        candidates = set()
        frequent_list = list(current_frequent.keys())
        
        for i in range(len(frequent_list)):
            for j in range(i + 1, len(frequent_list)):
                union = frequent_list[i] | frequent_list[j]
                if len(union) == k:
                    # Optional: Apriori pruning (all subsets of size k-1 must be frequent)
                    # For simplicity and speed in small catalogs, union check is sufficient
                    candidates.add(union)
                    
        # Count supports of candidate itemsets
        candidate_counts = {}
        for trans in transactions:
            for candidate in candidates:
                if candidate.issubset(trans):
                    candidate_counts[candidate] = candidate_counts.get(candidate, 0) + 1
                    
        # Prune candidates below support threshold
        next_frequent = {candidate: count for candidate, count in candidate_counts.items() if count >= min_count}
        
        if not next_frequent:
            break
            
        frequent_itemsets.update(next_frequent)
        current_frequent = next_frequent
        k += 1
        
    # Return normalized support fractions
    return {itemset: count / n_trans for itemset, count in frequent_itemsets.items()}

def generate_association_rules(frequent_itemsets: dict, min_confidence: float) -> list:
    """
    Mines association rules from frequent itemsets based on minimum confidence.
    
    Returns:
    - list of dicts: {"antecedent", "consequent", "support", "confidence", "lift"}
    """
    rules = []
    
    for itemset, support in frequent_itemsets.items():
        if len(itemset) < 2:
            continue
            
        # Generate all non-empty subsets of itemset
        items = list(itemset)
        n = len(items)
        subsets = []
        
        for i in range(1, 1 << n):
            subset = frozenset([items[j] for j in range(n) if (i & (1 << j))])
            if len(subset) < n:
                subsets.append(subset)
                
        # Calculate rules for each subset as antecedent
        for antecedent in subsets:
            consequent = itemset - antecedent
            support_antecedent = frequent_itemsets.get(antecedent, 0.0)
            
            if support_antecedent > 0:
                confidence = support / support_antecedent
                if confidence >= min_confidence:
                    support_consequent = frequent_itemsets.get(consequent, 0.0)
                    lift = confidence / support_consequent if support_consequent > 0 else 1.0
                    
                    rules.append({
                        "antecedent": antecedent,
                        "consequent": consequent,
                        "support": round(support, 4),
                        "confidence": round(confidence, 4),
                        "lift": round(lift, 4)
                    })
                    
    return rules

def recommend_items(rules: list, basket: set, top_n: int = 3) -> list:
    """
    Recommends products to buy next based on matching antecedents in the shopping cart.
    """
    if not basket:
        return []
        
    recommendations = {}
    
    for rule in rules:
        # Check if the user has all of the antecedent items in their basket
        # and none of the consequent items are currently in the basket
        if rule["antecedent"].issubset(basket):
            for item in rule["consequent"]:
                if item not in basket:
                    if item not in recommendations:
                        recommendations[item] = []
                    recommendations[item].append(rule)
                    
    # Format and rank recommendations
    ranked = []
    for item, matching_rules in recommendations.items():
        # Find the rule with the highest confidence
        strongest_rule = max(matching_rules, key=lambda r: r["confidence"])
        ranked.append({
            "item": item,
            "confidence": strongest_rule["confidence"],
            "lift": strongest_rule["lift"],
            "trigger": ", ".join(list(strongest_rule["antecedent"]))
        })
        
    # Sort by confidence, then lift descending
    ranked = sorted(ranked, key=lambda r: (r["confidence"], r["lift"]), reverse=True)
    return ranked[:top_n]
