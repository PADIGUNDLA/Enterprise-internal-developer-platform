import argparse


def calculate(cpu_requests, memory_gb, cpu_rate, memory_rate):
    cpu_cost = cpu_requests * cpu_rate
    memory_cost = memory_gb * memory_rate
    return cpu_cost + memory_cost


parser = argparse.ArgumentParser(description="Transparent local hypothetical cost estimate")
parser.add_argument("--cpu", type=float, default=0.5)
parser.add_argument("--memory-gb", type=float, default=0.5)
parser.add_argument("--cpu-rate", type=float, default=0.03)
parser.add_argument("--memory-rate", type=float, default=0.004)
args = parser.parse_args()
estimate = calculate(args.cpu, args.memory_gb, args.cpu_rate, args.memory_rate)
print(f"ESTIMATE (not an actual cloud bill): ${estimate:.4f} per hour")
