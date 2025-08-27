import sys
import os
import subprocess # To run the alignment scripts
import time
import matplotlib.pyplot as plt
import glob # To find input files easily

# --- Configuration ---
# Adjust these paths if your scripts are named differently or located elsewhere
BASIC_SCRIPT_PATH = './basic_3.py'      # Path to your basic alignment script
EFFICIENT_SCRIPT_PATH = './efficient_3.py' # Path to your efficient alignment script
PYTHON_EXECUTABLE = sys.executable     # Path to python3 executable (usually finds the right one)
# Example: PYTHON_EXECUTABLE = 'python3'

# --- Helper Functions (Copied from alignment scripts for string generation) ---
# Need these to calculate m and n for the x-axis without re-running alignment

def generate_string(base_string, indices):
    """
    Generates the final string based on the base string and insertion indices.
    (Same as in alignment scripts)
    """
    current_string = base_string
    for index in indices:
        idx = int(index)
        # Refined logic based on example: insert *after* index
        insert_pos = idx + 1
        current_string = current_string[:insert_pos] + current_string + current_string[insert_pos:]
    return current_string

def parse_input_for_lengths(file_path):
    """
    Parses the input file ONLY to generate strings and return their lengths (m, n).
    """
    try:
        with open(file_path, 'r') as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]

        if not lines:
            print(f"Warning: Input file '{file_path}' is empty. Skipping.")
            return None, None

        s1_base = lines[0]
        indices1 = []
        current_line = 1
        while current_line < len(lines) and lines[current_line].isdigit():
            indices1.append(int(lines[current_line]))
            current_line += 1

        if current_line >= len(lines) or not lines[current_line][0].isalpha():
             print(f"Warning: Format error in '{file_path}'. Skipping.")
             return None, None

        s2_base = lines[current_line]
        current_line += 1
        indices2 = []
        while current_line < len(lines) and lines[current_line].isdigit():
            indices2.append(int(lines[current_line]))
            current_line += 1

        s1 = generate_string(s1_base, indices1)
        s2 = generate_string(s2_base, indices2)

        return len(s1), len(s2)

    except Exception as e:
        print(f"Warning: Error parsing '{file_path}' for lengths: {e}. Skipping.")
        return None, None

# --- Main Plotting Logic ---

def run_alignment_script(script_path, input_file, output_file):
    """
    Runs the specified alignment script and returns True on success, False on failure.
    """
    command = [PYTHON_EXECUTABLE, script_path, input_file, output_file]
    print(f"  Running: {' '.join(command)}")
    try:
        # Increased timeout for potentially long runs on large datapoints
        process = subprocess.run(command, capture_output=True, text=True, check=True, timeout=120) # 120 seconds timeout
        # print(f"    Output:\n{process.stdout}") # Optional: print script output
        # if process.stderr:
        #     print(f"    Stderr:\n{process.stderr}") # Print errors if any
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running {script_path} on {input_file}:")
        print(f"  Return code: {e.returncode}")
        print(f"  Stdout: {e.stdout}")
        print(f"  Stderr: {e.stderr}")
        return False
    except subprocess.TimeoutExpired:
        print(f"Error: {script_path} on {input_file} timed out after 120 seconds.")
        return False
    except Exception as e:
        print(f"An unexpected error occurred running {script_path} on {input_file}: {e}")
        return False

def parse_output_file(output_file):

    try:
        with open(output_file, 'r') as f:
            lines = f.readlines()
        if len(lines) < 5:
            print(f"Warning: Output file '{output_file}' has fewer than 5 lines. Skipping.")
            return None, None, None

        cost = float(lines[0].strip()) # Cost might be needed for validation?
        time_ms = float(lines[3].strip())
        memory_kb = float(lines[4].strip())
        return cost, time_ms, memory_kb
    except FileNotFoundError:
        print(f"Warning: Output file '{output_file}' not found. Skipping.")
        return None, None, None
    except (ValueError, IndexError) as e:
        print(f"Warning: Error parsing '{output_file}': {e}. Skipping.")
        return None, None, None

def generate_plots(datapoints_dir):
    """
    Generates the Time vs Problem Size and Memory vs Problem Size plots.
    """
    if not os.path.isdir(datapoints_dir):
        print(f"Error: Datapoints directory '{datapoints_dir}' not found.")
        sys.exit(1)

    # Find all input files (e.g., *.txt) in the datapoints directory
    input_files = sorted(glob.glob(os.path.join(datapoints_dir, '*.txt'))) # Assumes .txt extension

    if not input_files:
        print(f"Error: No input files found in '{datapoints_dir}'.")
        sys.exit(1)

    print(f"Found {len(input_files)} input files in '{datapoints_dir}'.")

    results = [] # Store tuples: (problem_size, basic_time, basic_mem, eff_time, eff_mem)

    # Create temporary directories for outputs
    temp_output_dir_basic = './temp_outputs_basic'
    temp_output_dir_efficient = './temp_outputs_efficient'
    os.makedirs(temp_output_dir_basic, exist_ok=True)
    os.makedirs(temp_output_dir_efficient, exist_ok=True)

    for input_file in input_files:
        print(f"\nProcessing: {os.path.basename(input_file)}")
        base_name = os.path.basename(input_file)
        output_file_basic = os.path.join(temp_output_dir_basic, base_name.replace('.txt', '_basic_out.txt'))
        output_file_efficient = os.path.join(temp_output_dir_efficient, base_name.replace('.txt', '_eff_out.txt'))

        # 1. Get problem size (m+n)
        m, n = parse_input_for_lengths(input_file)
        if m is None or n is None:
            continue # Skip if parsing failed
        problem_size = m + n
        print(f"  Problem Size (m+n): {m} + {n} = {problem_size}")

        # 2. Run Basic Script
        basic_time, basic_mem = None, None
        if run_alignment_script(BASIC_SCRIPT_PATH, input_file, output_file_basic):
            _, basic_time, basic_mem = parse_output_file(output_file_basic)

        # 3. Run Efficient Script
        eff_time, eff_mem = None, None
        if run_alignment_script(EFFICIENT_SCRIPT_PATH, input_file, output_file_efficient):
            _, eff_time, eff_mem = parse_output_file(output_file_efficient)

        # 4. Store results if both runs were successful and parsed
        if basic_time is not None and eff_time is not None:
             results.append((problem_size, basic_time, basic_mem, eff_time, eff_mem))
             print(f"  Results: Basic(T={basic_time:.2f}ms, M={basic_mem:.2f}KB), Efficient(T={eff_time:.2f}ms, M={eff_mem:.2f}KB)")
        else:
            print("  Skipping data point due to errors in script execution or output parsing.")


    # 5. Plotting
    if not results:
        print("\nNo valid data points collected. Cannot generate plots.")
        # Clean up temp dirs?
        # shutil.rmtree(temp_output_dir_basic)
        # shutil.rmtree(temp_output_dir_efficient)
        sys.exit(1)

    # Sort results by problem size for cleaner plots
    results.sort(key=lambda x: x[0])

    problem_sizes = [r[0] for r in results]
    basic_times = [r[1] for r in results]
    basic_mems = [r[2] for r in results]
    eff_times = [r[3] for r in results]
    eff_mems = [r[4] for r in results]

    # Plot 1: Time vs Problem Size
    plt.figure(figsize=(10, 6))
    plt.plot(problem_sizes, basic_times, marker='o', linestyle='-', label='Basic Algorithm')
    plt.plot(problem_sizes, eff_times, marker='x', linestyle='--', label='Efficient Algorithm')
    plt.xlabel('Problem Size (m + n)')
    plt.ylabel('CPU Time (milliseconds)')
    plt.title('CPU Time vs. Problem Size')
    plt.legend()
    plt.grid(True)
    time_plot_filename = 'time_vs_problem_size.png'
    plt.savefig(time_plot_filename)
    print(f"\nTime plot saved as '{time_plot_filename}'")
    # plt.show() # Uncomment to display plot immediately

    # Plot 2: Memory vs Problem Size
    plt.figure(figsize=(10, 6))
    plt.plot(problem_sizes, basic_mems, marker='o', linestyle='-', label='Basic Algorithm')
    plt.plot(problem_sizes, eff_mems, marker='x', linestyle='--', label='Efficient Algorithm')
    plt.xlabel('Problem Size (m + n)')
    plt.ylabel('Memory Usage (Kilobytes)')
    plt.title('Memory Usage vs. Problem Size')
    plt.legend()
    plt.grid(True)
    memory_plot_filename = 'memory_vs_problem_size.png'
    plt.savefig(memory_plot_filename)
    print(f"Memory plot saved as '{memory_plot_filename}'")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python plot_generator.py <datapoints_directory>")
        print("Example: python plot_generator.py ./datapoints")
        sys.exit(1)

    datapoints_folder = sys.argv[1]
    generate_plots(datapoints_folder)
