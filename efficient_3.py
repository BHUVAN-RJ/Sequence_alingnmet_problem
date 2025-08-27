import sys
import time
import psutil
import os


DELTA = 30

ALPHA = {
    ('A', 'A'): 0, ('A', 'C'): 110, ('A', 'G'): 48, ('A', 'T'): 94,
    ('C', 'A'): 110, ('C', 'C'): 0, ('C', 'G'): 118, ('C', 'T'): 48,
    ('G', 'A'): 48, ('G', 'C'): 118, ('G', 'G'): 0, ('G', 'T'): 110,
    ('T', 'A'): 94, ('T', 'C'): 48, ('T', 'G'): 110, ('T', 'T'): 0,
}

def string_generation_for_input(base_string, indices):
    current_string = base_string
    for index in indices:
        idx = int(index)
        if 0 <= idx < len(current_string):
             current_string = current_string[:idx + 1] + current_string + current_string[idx + 1:]
        elif idx == len(current_string):
             current_string = current_string + current_string
        else:
             current_string = current_string[:idx + 1] + current_string + current_string[idx + 1:]
    return current_string


def parse_input_main(file_path):
        with open(file_path, 'r') as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]

        s1_base = lines[0]
        indices1 = []
        current_line = 1
        while current_line < len(lines) and lines[current_line].isdigit():
            indices1.append(int(lines[current_line]))
            current_line += 1

        s2_base = lines[current_line]
        current_line += 1
        indices2 = []
        while current_line < len(lines) and lines[current_line].isdigit():
            indices2.append(int(lines[current_line]))
            current_line += 1

        s1 = string_generation_for_input(s1_base, indices1)
        s2 = string_generation_for_input(s2_base, indices2)
        return s1, s2
def space_efficient(s1, s2):
    if not isinstance(s1, str) or not isinstance(s2, str):
        return []

    m = len(s1)
    n = len(s2)
    prev_row = [0] * (n + 1)
    current_row = [0] * (n + 1)

    for j in range(n + 1):
        prev_row[j] = j * DELTA

    for i in range(1, m + 1):
        current_row[0] = i * DELTA
        for j in range(1, n + 1):
            char1 = s1[i - 1]
            char2 = s2[j - 1]
            match_cost = prev_row[j - 1] + ALPHA.get((char1, char2), float('inf'))
            gap_s1_cost = prev_row[j] + DELTA
            gap_s2_cost = current_row[j - 1] + DELTA
            current_row[j] = min(match_cost, gap_s1_cost, gap_s2_cost)
        prev_row[:] = current_row
    return prev_row


def basic_align_small(s1, s2):
    m = len(s1)
    n = len(s2)

    opt = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(m + 1):
        opt[i][0] = i * DELTA
    for j in range(n + 1):
        opt[0][j] = j * DELTA

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            match_cost = opt[i - 1][j - 1] + ALPHA.get((s1[i - 1], s2[j - 1]), float('inf'))
            gap_s1_cost = opt[i - 1][j] + DELTA
            gap_s2_cost = opt[i][j - 1] + DELTA
            opt[i][j] = min(match_cost, gap_s1_cost, gap_s2_cost)

    aligned_s1 = ""
    aligned_s2 = ""
    i, j = m, n
    while i > 0 or j > 0:
        current_cost = opt[i][j] if i >= 0 and j >= 0 else float('inf')

        cost_diag = float('inf')
        if i > 0 and j > 0:
             cost_diag = opt[i - 1][j - 1] + ALPHA.get((s1[i - 1], s2[j - 1]), float('inf'))

        cost_up = float('inf')
        if i > 0:
            cost_up = opt[i - 1][j] + DELTA

        cost_left = float('inf')
        if j > 0:
            cost_left = opt[i][j - 1] + DELTA
        if i > 0 and j > 0 and current_cost == cost_diag:
            aligned_s1 = s1[i - 1] + aligned_s1
            aligned_s2 = s2[j - 1] + aligned_s2
            i -= 1
            j -= 1
        elif i > 0 and current_cost == cost_up:
            aligned_s1 = s1[i - 1] + aligned_s1
            aligned_s2 = "_" + aligned_s2
            i -= 1
        elif j > 0 and current_cost == cost_left:
            aligned_s1 = "_" + aligned_s1
            aligned_s2 = s2[j - 1] + aligned_s2
            j -= 1
        elif i > 0:
             aligned_s1 = s1[i - 1] + aligned_s1
             aligned_s2 = "_" + aligned_s2
             i -= 1
        elif j > 0:
             aligned_s1 = "_" + aligned_s1
             aligned_s2 = s2[j - 1] + aligned_s2
             j -= 1
        else:
            break
    min_cost = opt[m][n]
    return min_cost, aligned_s1, aligned_s2

def efficient_algo(s1, s2):
    m = len(s1)
    n = len(s2)
    if m == 0:
        return n * DELTA, "_" * n, s2
    if n == 0:
        return m * DELTA, s1, "_" * m

    if m == 1 or n == 1:
        return basic_align_small(s1, s2)

    mid = m // 2

    costs_left = space_efficient(s1[:mid], s2)
    if not costs_left:
         print("error left")
         return float('inf'), "", ""

    s1_rev = s1[mid:][::-1]
    s2_rev = s2[::-1]
    costs_right_rev = space_efficient(s1_rev, s2_rev)
    if not costs_right_rev:
        print("error right")
        return float('inf'), "", ""

    costs_right = costs_right_rev[::-1]

    min_split_cost = float('inf')
    split_k = -1
    for k in range(n + 1):
        total_cost = costs_left[k] + costs_right[k]
        if total_cost < min_split_cost:
            min_split_cost = total_cost
            split_k = k

    if split_k == -1:
       print("No good split point found.")
       split_k = n // 2


    cost1, aligned_s1_top, aligned_s2_top = efficient_algo(s1[:mid], s2[:split_k])

    cost2, aligned_s1_bottom, aligned_s2_bottom = efficient_algo(s1[mid:], s2[split_k:])

    aligned_s1 = aligned_s1_top + aligned_s1_bottom
    aligned_s2 = aligned_s2_top + aligned_s2_bottom
    return min_split_cost, aligned_s1, aligned_s2


def process_memory():
    process = psutil.Process(os.getpid())
    memory_info = process.memory_info()
    try:
        mem_full_info = process.memory_full_info()
        memory_consumed = int(mem_full_info.uss / 1024) if hasattr(mem_full_info, 'uss') else int(memory_info.rss / 1024)
    except (psutil.AccessDenied, AttributeError, NotImplementedError):
         memory_consumed = int(memory_info.rss / 1024)
    return memory_consumed

if __name__ == "__main__":
    input_file_path = sys.argv[1]
    output_file_path = sys.argv[2]

    s1, s2 = parse_input_main(input_file_path)
    if s1 is None or s2 is None:
        sys.exit(1)

    start_time = time.time()
    memory_before = process_memory()

    try:
        min_cost, aligned_s1, aligned_s2 = efficient_algo(s1, s2)
    except RecursionError:
        print("Maximum recursion error")
        sys.exit(1)

    end_time = time.time()
    time_taken = (end_time - start_time) * 1000

    memory_after = process_memory()
    memory_consumed = memory_after

    output_dir = os.path.dirname(output_file_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    with open(output_file_path, 'w') as f:
            f.write(f"{min_cost}\n")
            f.write(f"{aligned_s1}\n")
            f.write(f"{aligned_s2}\n")
            f.write(f"{time_taken:.4f}\n")
            f.write(f"{memory_consumed:.4f}\n")
