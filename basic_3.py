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


def string_generator(base_string, indices):
    current_string = base_string
    for index_val in indices:
        idx = int(index_val)
        insert_pos = idx + 1
        if 0 <= insert_pos <= len(current_string):
            current_string = current_string[:insert_pos] + current_string + current_string[insert_pos:]
        else:
            print("Insertion error")
            current_string = current_string[:idx + 1] + current_string + current_string[idx + 1:]
    return current_string


def parse_input_main(file_path):
        with open(file_path, 'r') as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]

        if not lines:
            print(f"Error: Input file '{file_path}' is empty.")
            return None, None

        s1_base = lines[0]
        indices1 = []
        current_line = 1
        while current_line < len(lines) and lines[current_line].isdigit():
            indices1.append(int(lines[current_line]))
            current_line += 1

        if current_line >= len(lines) or not lines[current_line][0].isalpha():
            print(f"Error: Format error in '{file_path}'. Expected second base string.")
            return None, None

        s2_base = lines[current_line]
        current_line += 1
        indices2 = []
        while current_line < len(lines) and lines[current_line].isdigit():
            indices2.append(int(lines[current_line]))
            current_line += 1

        s1 = string_generator(s1_base, indices1)
        s2 = string_generator(s2_base, indices2)
        return s1, s2

def _process_memory():

    process = psutil.Process(os.getpid())
    memory_info = process.memory_info()
    try:
        mem_full_info = process.memory_full_info()
        memory_consumed = int(mem_full_info.uss / 1024) if hasattr(mem_full_info, 'uss') else int(
            memory_info.rss / 1024)
    except (psutil.AccessDenied, AttributeError, NotImplementedError):
        memory_consumed = int(memory_info.rss / 1024)
    return float(memory_consumed)


def alignment(s1, s2):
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

    memory_at_peak_dp = _process_memory()

    aligned_s1 = ""
    aligned_s2 = ""
    i_bt, j_bt = m, n
    while i_bt > 0 or j_bt > 0:
        current_cost_bt = opt[i_bt][j_bt]

        cost_diag_bt = float('inf')
        if i_bt > 0 and j_bt > 0:
            cost_diag_bt = opt[i_bt - 1][j_bt - 1] + ALPHA.get((s1[i_bt - 1], s2[j_bt - 1]), float('inf'))

        cost_up_bt = float('inf')
        if i_bt > 0:
            cost_up_bt = opt[i_bt - 1][j_bt] + DELTA

        cost_left_bt = float('inf')
        if j_bt > 0:
            cost_left_bt = opt[i_bt][j_bt - 1] + DELTA

        if i_bt > 0 and j_bt > 0 and current_cost_bt == cost_diag_bt:
            aligned_s1 = s1[i_bt - 1] + aligned_s1
            aligned_s2 = s2[j_bt - 1] + aligned_s2
            i_bt -= 1
            j_bt -= 1
        elif i_bt > 0 and current_cost_bt == cost_up_bt:
            aligned_s1 = s1[i_bt - 1] + aligned_s1
            aligned_s2 = "_" + aligned_s2
            i_bt -= 1
        elif j_bt > 0 and current_cost_bt == cost_left_bt:
            aligned_s1 = "_" + aligned_s1
            aligned_s2 = s2[j_bt - 1] + aligned_s2
            j_bt -= 1
        elif i_bt > 0:
            aligned_s1 = s1[i_bt - 1] + aligned_s1
            aligned_s2 = "_" + aligned_s2
            i_bt -= 1
        elif j_bt > 0:
            aligned_s1 = "_" + aligned_s1
            aligned_s2 = s2[j_bt - 1] + aligned_s2
            j_bt -= 1
        else:
            break

    min_cost = opt[m][n]
    return min_cost, aligned_s1, aligned_s2, memory_at_peak_dp


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python basic_3.py <input_file> <output_file>")
        sys.exit(1)

    input_file_path = sys.argv[1]
    output_file_path = sys.argv[2]

    s1, s2 = parse_input_main(input_file_path)
    if s1 is None or s2 is None:
        sys.exit(1)

    problem_size = len(s1) + len(s2)

    start_time = time.time()

    min_cost, aligned_s1, aligned_s2, memory_consumed_kb = alignment(s1, s2)

    end_time = time.time()
    time_taken_ms = (end_time - start_time) * 1000


    output_dir = os.path.dirname(output_file_path)
    if output_dir and not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir)
            except OSError as e:
                print(f"Warning: Could not create output directory '{output_dir}': {e}")

    with open(output_file_path, 'w') as f:
            f.write(f"{min_cost}\n")
            f.write(f"{aligned_s1}\n")
            f.write(f"{aligned_s2}\n")
            f.write(f"{time_taken_ms:.4f}\n")
            f.write(f"{memory_consumed_kb:.4f}\n")
            f.write(f"{problem_size}\n")
