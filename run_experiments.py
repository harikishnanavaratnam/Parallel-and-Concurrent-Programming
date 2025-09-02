#!/usr/bin/env python3
"""Linked List Concurrency Experiment Runner"""

import subprocess
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats
import time
import os
from matplotlib.ticker import MultipleLocator

class ExperimentRunner:
    def __init__(self, binary_path="./linkedlist_test.exe"):
        self.binary_path = binary_path
        self.results = {}
        
    def run_single_experiment(self, n, m, mm, mi, md, threads, mode, seed=None):
        """Run a single experiment and return execution time"""
        cmd = [
            self.binary_path,
            str(n),
            str(m), 
            str(mm),
            str(mi),
            str(md),
            str(threads),
            mode
        ]
        
        if seed:
            cmd.extend([str(seed)])
            
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            if result.returncode == 0:
                parts = result.stdout.strip().split(',')
                if len(parts) >= 9:
                    return float(parts[8])
            else:
                print(f"Error running experiment: {result.stderr}")
                return None
        except subprocess.TimeoutExpired:
            print(f"Experiment timed out: {' '.join(cmd)}")
            return None
        except Exception as e:
            print(f"Exception running experiment: {e}")
            return None
            
    def run_with_confidence_interval(self, n, m, mm, mi, md, threads, mode, 
                                   target_accuracy=0.05, max_runs=250, initial_runs=10):
        """Run experiments until we achieve target accuracy (±5% at 95% confidence)"""
        times = []
        seeds = []
        
        for i in range(initial_runs):
            seed = int(time.time() * 1000) + i
            elapsed = self.run_single_experiment(n, m, mm, mi, md, threads, mode, seed)
            if elapsed is not None:
                times.append(elapsed)
                seeds.append(seed)
            time.sleep(0.1)
            
        run_count = initial_runs
        while run_count < max_runs:
            mean_time = np.mean(times)
            std_time = np.std(times, ddof=1)
            n_samples = len(times)
            
            if n_samples < 2:
                break
                
            t_critical = stats.t.ppf(0.975, n_samples - 1)
            half_width = t_critical * std_time / np.sqrt(n_samples)
            relative_half_width = half_width / mean_time
            
            print(f"{mode}, {threads} threads: {n_samples} runs, "
                  f"mean={mean_time:.6f}s, std={std_time:.6f}s, "
                  f"CI_half_width={half_width:.6f}s, relative={relative_half_width:.3f}")
            
            if relative_half_width <= target_accuracy:
                print(f"✓ Achieved target accuracy ({target_accuracy*100}%) after {n_samples} runs")
                break
                
            for i in range(min(5, max_runs - run_count)):
                seed = int(time.time() * 1000) + run_count + i
                elapsed = self.run_single_experiment(n, m, mm, mi, md, threads, mode, seed)
                if elapsed is not None:
                    times.append(elapsed)
                    seeds.append(seed)
                run_count += 1
                time.sleep(0.1)
        
        return {
            'times': times,
            'seeds': seeds,
            'mean': np.mean(times),
            'std': np.std(times, ddof=1),
            'n_runs': len(times)
        }
    
    def run_all_experiments(self):
        """Run all experiments for the assignment cases"""
        
        print("=== Case 1: Read-heavy workload (99% member, 0.5% insert, 0.5% delete) ===")
        case1_results = {}
        
        case1_results['serial'] = {}
        print(f"\nRunning Case 1: serial, 1 thread")
        result = self.run_with_confidence_interval(
            n=1000, m=10000, mm=0.99, mi=0.005, md=0.005, 
            threads=1, mode='serial'
        )
        case1_results['serial'][1] = result
        
        for mode in ['mutex', 'rwlock']:
            case1_results[mode] = {}
            for threads in [1, 2, 4, 8]:
                print(f"\nRunning Case 1: {mode}, {threads} threads")
                result = self.run_with_confidence_interval(
                    n=1000, m=10000, mm=0.99, mi=0.005, md=0.005, 
                    threads=threads, mode=mode
                )
                case1_results[mode][threads] = result
                
        print("\n=== Case 2: Balanced workload (90% member, 5% insert, 5% delete) ===")
        case2_results = {}
        
        case2_results['serial'] = {}
        print(f"\nRunning Case 2: serial, 1 thread")
        result = self.run_with_confidence_interval(
            n=1000, m=10000, mm=0.90, mi=0.05, md=0.05, 
            threads=1, mode='serial'
        )
        case2_results['serial'][1] = result
        
        for mode in ['mutex', 'rwlock']:
            case2_results[mode] = {}
            for threads in [1, 2, 4, 8]:
                print(f"\nRunning Case 2: {mode}, {threads} threads")
                result = self.run_with_confidence_interval(
                    n=1000, m=10000, mm=0.90, mi=0.05, md=0.05, 
                    threads=threads, mode=mode
                )
                case2_results[mode][threads] = result
                
        print("\n=== Case 3: Write-heavy workload (50% member, 25% insert, 25% delete) ===")
        case3_results = {}
        
        case3_results['serial'] = {}
        print(f"\nRunning Case 3: serial, 1 thread")
        result = self.run_with_confidence_interval(
            n=1000, m=10000, mm=0.50, mi=0.25, md=0.25, 
            threads=1, mode='serial'
        )
        case3_results['serial'][1] = result
        
        for mode in ['mutex', 'rwlock']:
            case3_results[mode] = {}
            for threads in [1, 2, 4, 8]:
                print(f"\nRunning Case 3: {mode}, {threads} threads")
                result = self.run_with_confidence_interval(
                    n=1000, m=10000, mm=0.50, mi=0.25, md=0.25, 
                    threads=threads, mode=mode
                )
                case3_results[mode][threads] = result
        
        self.results = {
            'case1': case1_results,
            'case2': case2_results, 
            'case3': case3_results
        }
        
        return self.results
    
    def save_results(self, filename="experiment_results.csv"):
        """Save results to CSV file"""
        with open(filename, 'w') as f:
            f.write("case,mode,threads,mean_time,std_time,n_runs,seeds\n")
            for case_name, case_data in self.results.items():
                for mode, mode_data in case_data.items():
                    for threads, result in mode_data.items():
                        seeds_str = ','.join(map(str, result['seeds']))
                        f.write(f"{case_name},{mode},{threads},{result['mean']:.6f},"
                               f"{result['std']:.6f},{result['n_runs']},{seeds_str}\n")
        print(f"Results saved to {filename}")
    
    def plot_results(self, case_name, case_data):
        """Create plots for a specific case and return (performance_fig, speedup_fig)"""
        modes = ['serial', 'mutex', 'rwlock']
        colors = ['blue', 'red', 'green']
        markers = ['o', 's', '^']
        
        fig_perf, ax_perf = plt.subplots(figsize=(10, 6))
        
        for i, mode in enumerate(modes):
            if mode == 'serial':
                threads = [1]
                means = [case_data[mode][1]['mean']]
                stds = [case_data[mode][1]['std']]
            else:
                threads = [1, 2, 4, 8]
                means = []
                stds = []
                for t in threads:
                    if t in case_data[mode]:
                        means.append(case_data[mode][t]['mean'])
                        stds.append(case_data[mode][t]['std'])
                    else:
                        means.append(np.nan)
                        stds.append(np.nan)
            
            ax_perf.errorbar(threads, means, yerr=stds, 
                             label=mode.capitalize(), 
                             color=colors[i], marker=markers[i], 
                             capsize=5, capthick=2, linewidth=2, markersize=8)
        
        ax_perf.set_xlabel('Number of Threads')
        ax_perf.set_ylabel('Execution Time (seconds)')
        ax_perf.set_title(f'Performance Comparison - {case_name.upper()}')
        ax_perf.legend()
        ax_perf.grid(True, alpha=0.3)
        ax_perf.set_xscale('log', base=2)
        ax_perf.set_xticks([1, 2, 4, 8])
        ax_perf.set_xticklabels([1, 2, 4, 8])
        
        fig_speed, ax_speed = plt.subplots(figsize=(10, 6))
        serial_mean = case_data['serial'][1]['mean']
        
        max_speedup_observed = 0.0
        for i, mode in enumerate(modes):
            if mode == 'serial':
                continue
            threads = [1, 2, 4, 8]
            speedups = []
            speedup_stds = []
            for t in threads:
                if t in case_data[mode]:
                    speedup = serial_mean / case_data[mode][t]['mean']
                    speedup_std = speedup * np.sqrt(
                        (case_data['serial'][1]['std']/serial_mean)**2 + 
                        (case_data[mode][t]['std']/case_data[mode][t]['mean'])**2
                    )
                    speedups.append(speedup)
                    speedup_stds.append(speedup_std)
                    if not np.isnan(speedup):
                        max_speedup_observed = max(max_speedup_observed, speedup)
                else:
                    speedups.append(np.nan)
                    speedup_stds.append(np.nan)
            
            ax_speed.errorbar(threads, speedups, yerr=speedup_stds,
                              label=f'{mode.capitalize()} Speedup',
                              color=colors[i], marker=markers[i],
                              capsize=5, capthick=2, linewidth=2, markersize=8)
        
        ax_speed.set_xlabel('Number of Threads')
        ax_speed.set_ylabel('Speedup')
        ax_speed.set_title(f'Speedup vs Serial - {case_name.upper()}')
        ax_speed.legend()
        ax_speed.grid(True, alpha=0.3)
        ax_speed.set_xscale('log', base=2)
        ax_speed.set_xticks([1, 2, 4, 8])
        ax_speed.set_xticklabels([1, 2, 4, 8])
        
        ax_speed.plot(threads, threads, 'k--', alpha=0.5, label='Ideal Speedup')
        ax_speed.legend()

        # Adaptive y-axis scaling and tick density to avoid cluttered labels
        try:
            observed_max = max_speedup_observed if max_speedup_observed > 0 else 1.0
            headroom = 1.15
            candidate_limit = observed_max * headroom
            ideal_cap = max(threads)
            upper_limit = min(max(candidate_limit, 1.0), ideal_cap)
            upper_limit = np.ceil(upper_limit * 10.0) / 10.0
            ax_speed.set_ylim(0, upper_limit)
        except Exception:
            ax_speed.set_ylim(0, 2.0)

        y_range = ax_speed.get_ylim()[1] - ax_speed.get_ylim()[0]
        if y_range <= 1.0:
            ax_speed.yaxis.set_major_locator(MultipleLocator(0.1))
            ax_speed.yaxis.set_minor_locator(MultipleLocator(0.05))
        elif y_range <= 2.0:
            ax_speed.yaxis.set_major_locator(MultipleLocator(0.2))
            ax_speed.yaxis.set_minor_locator(MultipleLocator(0.1))
        elif y_range <= 4.0:
            ax_speed.yaxis.set_major_locator(MultipleLocator(0.5))
            ax_speed.yaxis.set_minor_locator(MultipleLocator(0.25))
        else:
            ax_speed.yaxis.set_major_locator(MultipleLocator(1.0))
            ax_speed.yaxis.set_minor_locator(MultipleLocator(0.5))

        # Hide minor tick labels to reduce clutter; keep minor tick marks
        ax_speed.tick_params(axis='y', which='minor', labelleft=False)
        fig_speed.tight_layout()

        return fig_perf, fig_speed
    
    def generate_all_plots(self):
        """Generate all plots"""
        case_names = {
            'case1': 'Case 1: Read-heavy (99% member)',
            'case2': 'Case 2: Balanced (90% member)', 
            'case3': 'Case 3: Write-heavy (50% member)'
        }
        
        for case_name, case_data in self.results.items():
            fig_perf, fig_speed = self.plot_results(case_name, case_data)
            fig_perf.savefig(f'{case_name}_performance.png', dpi=300, bbox_inches='tight')
            fig_speed.savefig(f'{case_name}_speedup.png', dpi=300, bbox_inches='tight')
            plt.close(fig_perf)
            plt.close(fig_speed)

        plt.show()

def main():
    runner = ExperimentRunner()
    
    print("Linked List Concurrency Experiment Runner")
    print("=========================================")
    
    if not os.path.exists(runner.binary_path):
        print(f"Error: Binary {runner.binary_path} not found. Please compile first.")
        return
    
    results = runner.run_all_experiments()
    runner.save_results()
    runner.generate_all_plots()
    
    print("\nExperiment completed successfully!")
    print("Check the generated CSV file and PNG plots for results.")

if __name__ == "__main__":
    main()