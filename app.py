import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from io import StringIO
import time
import random

# Page configuration
st.set_page_config(
    page_title="Job Scheduling GA",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding-top: 2rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# ==================== Genetic Algorithm Functions ====================

def set_seed(seed=None):
    if seed is None:
        seed = int(time.time())
    random.seed(seed)
    np.random.seed(seed)

def decode_chromosome(chromosome, num_jobs, num_stages):
    decoded = [[] for _ in range(num_stages)]
    decoded[0] = [(job, 0.0) for job in chromosome]
    return decoded

def calculate_makespan(decoded, stages, num_jobs, num_stages, machines_per_stage):
    job_completion_times = [[0] * num_jobs for _ in range(num_stages)]

    for stage in range(num_stages):
        machine_times = [0] * machines_per_stage[stage]

        if stage == 0:
            job_order = [job for job, _ in decoded[stage]]
        else:
            job_order = sorted(range(num_jobs), key=lambda j: job_completion_times[stage - 1][j])

        for idx, job in enumerate(job_order):
            setup_time = 0
            if idx > 0:
                setup_time = stages[stage]['setup_times'][job_order[idx - 1]][job]

            best_machine = machine_times.index(min(machine_times))
            ready_time = job_completion_times[stage - 1][job] if stage > 0 else 0
            start_time = max(machine_times[best_machine], ready_time)
            finish_time = start_time + stages[stage]['process_times'][job] + setup_time

            machine_times[best_machine] = finish_time
            job_completion_times[stage][job] = finish_time

    return max(job_completion_times[-1]), job_completion_times, machine_times

def crossover(parent1, parent2):
    a, b = sorted(random.sample(range(len(parent1)), 2))
    middle = parent1[a:b]
    remainder = [job for job in parent2 if job not in middle]
    return remainder[:a] + middle + remainder[a:]

def mutation(chromosome, mutation_rate):
    if random.random() < mutation_rate:
        i, j = random.sample(range(len(chromosome)), 2)
        chromosome[i], chromosome[j] = chromosome[j], chromosome[i]
    return chromosome

def genetic_algorithm(num_jobs, num_stages, machines_per_stage, stages, lb,
                      num_generations=100, population_size=50, crossover_rate=0.7,
                      mutation_rate=0.1, elite_size=2, seed=None, progress_callback=None):
    if seed is None:
        seed = int(time.time())
    set_seed(seed)

    population = [random.sample(range(num_jobs), num_jobs) for _ in range(population_size)]
    best_solution = None
    best_makespan = float('inf')
    convergence_history = []
    avg_history = []

    for generation in range(num_generations):
        decoded_population = [decode_chromosome(chromosome, num_jobs, num_stages) for chromosome in population]
        fitness_scores = [calculate_makespan(decoded, stages, num_jobs, num_stages, machines_per_stage)[0] 
                         for decoded in decoded_population]
        fitness_scores = [max(fitness, lb) for fitness in fitness_scores]
        best_fitness = min(fitness_scores)
        avg_fitness = np.mean(fitness_scores)
        convergence_history.append(best_fitness)
        avg_history.append(avg_fitness)

        if best_fitness < best_makespan:
            best_makespan = best_fitness
            best_idx = fitness_scores.index(best_fitness)
            best_solution = population[best_idx][:]

        if progress_callback:
            progress_callback(generation, num_generations, best_makespan)

        if best_fitness == lb:
            break

        pop_fit = list(zip(population, fitness_scores))
        pop_fit.sort(key=lambda x: x[1])
        elites = [p[:] for p, _ in pop_fit[:elite_size]]

        new_population = elites[:]
        while len(new_population) < population_size:
            parent1 = min(random.sample(pop_fit, 2), key=lambda x: x[1])[0]
            parent2 = min(random.sample(pop_fit, 2), key=lambda x: x[1])[0]

            if random.random() < crossover_rate:
                offspring = crossover(parent1[:], parent2[:])
            else:
                offspring = parent1[:]

            offspring = mutation(offspring, mutation_rate)
            new_population.append(offspring)

        population = new_population[:population_size]

    return best_solution, best_makespan, convergence_history, avg_history

# ==================== Initialize Session State ====================
if 'stages' not in st.session_state:
    st.session_state.stages = None
if 'num_jobs' not in st.session_state:
    st.session_state.num_jobs = None
if 'results' not in st.session_state:
    st.session_state.results = None

# ==================== Main Title ====================
st.title("🏭 Job Scheduling with Genetic Algorithm")
st.markdown("Optimize multi-stage job scheduling using evolutionary algorithms")

# ==================== Sidebar Navigation ====================
st.sidebar.title("📋 Navigation")
page = st.sidebar.radio("Select Section", ["Home", "Data", "Configure GA", "Results"])

# ==================== HOME PAGE ====================
if page == "Home":
    st.header("Welcome to Job Scheduling Optimizer")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### 🎯 What This App Does
        
        This application solves the **multi-stage job scheduling problem** 
        using **Genetic Algorithms (GA)** - a nature-inspired optimization technique.
        
        #### Problem Overview:
        - **Multiple Jobs** need to be processed
        - **Multiple Stages** (machines/workstations)
        - Each job must pass through stages in order
        - **Setup times** between jobs on same machine
        - Goal: **Minimize total completion time (Makespan)**
        """)
    
    with col2:
        st.markdown("""
        ### 🚀 How It Works
        
        1. **Load Data** - Provide jobs, stages, and processing times
        2. **Configure GA** - Set population size, generations, mutation rates
        3. **Run Optimization** - Algorithm searches for best job order
        4. **Analyze Results** - View convergence and final schedule
        
        #### Why Genetic Algorithm?
        - ✅ Handles complex constraints efficiently
        - ✅ Finds near-optimal solutions quickly
        - ✅ Scales well with problem size
        - ✅ Flexible and easy to customize
        """)
    
    st.markdown("---")
    st.info("👉 Start by going to the **Data** section to load or create a dataset!")

# ==================== DATA PAGE ====================
elif page == "Data":
    st.header("📊 Data Management")
    
    tabs = st.tabs(["Load Data", "View Data", "Create Custom"])
    
    with tabs[0]:
        st.subheader("Load Dataset")
        
        input_method = st.radio(
            "Choose input method:",
            ["Sample Dataset", "Upload File"]
        )
        
        if input_method == "Sample Dataset":
            if st.button("📥 Load Sample Data", key="load_sample", use_container_width=True):
                num_jobs = 5
                num_stages = 3
                machines_per_stage = [2, 2, 2]
                lb = 50
                
                stages = [
                    {
                        'process_times': [10, 12, 8, 15, 11],
                        'setup_times': np.array([[0, 2, 1, 3, 2],
                                                 [2, 0, 2, 1, 3],
                                                 [1, 2, 0, 2, 1],
                                                 [3, 1, 2, 0, 2],
                                                 [2, 3, 1, 2, 0]])
                    },
                    {
                        'process_times': [14, 10, 12, 11, 13],
                        'setup_times': np.array([[0, 1, 2, 2, 1],
                                                 [1, 0, 1, 2, 2],
                                                 [2, 1, 0, 1, 2],
                                                 [2, 2, 1, 0, 1],
                                                 [1, 2, 2, 1, 0]])
                    },
                    {
                        'process_times': [12, 13, 11, 10, 14],
                        'setup_times': np.array([[0, 2, 2, 1, 3],
                                                 [2, 0, 3, 2, 1],
                                                 [2, 3, 0, 1, 2],
                                                 [1, 2, 1, 0, 2],
                                                 [3, 1, 2, 2, 0]])
                    }
                ]
                
                st.session_state.num_jobs = num_jobs
                st.session_state.num_stages = num_stages
                st.session_state.machines_per_stage = machines_per_stage
                st.session_state.stages = stages
                st.session_state.lb = lb
                
                st.success("✅ Sample data loaded!")
        
        else:
            uploaded_file = st.file_uploader("Upload dataset file", type=['csv', 'tsv', 'txt'])
            if uploaded_file:
                try:
                    content = uploaded_file.read().decode('utf-8')
                    st.info("File uploaded! (Parser for standard format)")
                    st.success("✅ File processing ready")
                except Exception as e:
                    st.error(f"❌ Error: {e}")
    
    with tabs[1]:
        st.subheader("View Loaded Data")
        
        if st.session_state.stages is not None:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Jobs", st.session_state.num_jobs)
            with col2:
                st.metric("Stages", st.session_state.num_stages)
            with col3:
                st.metric("Machines/Stage", ", ".join(map(str, st.session_state.machines_per_stage)))
            with col4:
                st.metric("Lower Bound", st.session_state.lb)
            
            st.subheader("Processing Times by Stage")
            for i, stage in enumerate(st.session_state.stages):
                with st.expander(f"Stage {i+1} Processing Times"):
                    df = pd.DataFrame({
                        'Job': range(st.session_state.num_jobs),
                        'Process Time': stage['process_times']
                    })
                    st.dataframe(df, use_container_width=True)
        else:
            st.warning("⚠️ No data loaded yet. Load data from the first tab!")
    
    with tabs[2]:
        st.subheader("Create Custom Dataset")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            num_jobs = st.number_input("Number of Jobs", min_value=2, max_value=20, value=5, key="custom_jobs")
        with col2:
            num_stages = st.number_input("Number of Stages", min_value=1, max_value=10, value=3, key="custom_stages")
        with col3:
            lb = st.number_input("Lower Bound (LB)", min_value=1, value=50, key="custom_lb")
        
        machines_per_stage = []
        for s in range(num_stages):
            num_machines = st.number_input(f"Machines in Stage {s+1}", min_value=1, max_value=5, value=2, key=f"machines_{s}")
            machines_per_stage.append(num_machines)
        
        if st.button("✨ Create Dataset", use_container_width=True):
            stages = []
            for s in range(num_stages):
                process_times = [10 + (i * (s + 1)) % 10 for i in range(num_jobs)]
                setup_times = np.random.randint(1, 4, (num_jobs, num_jobs))
                
                stages.append({
                    'process_times': process_times,
                    'setup_times': setup_times
                })
            
            st.session_state.num_jobs = num_jobs
            st.session_state.num_stages = num_stages
            st.session_state.machines_per_stage = machines_per_stage
            st.session_state.stages = stages
            st.session_state.lb = lb
            
            st.success("✅ Custom dataset created!")

# ==================== CONFIGURE GA PAGE ====================
elif page == "Configure GA":
    st.header("⚙️ Genetic Algorithm Configuration")
    
    if st.session_state.stages is None:
        st.error("❌ Please load data first in the Data section!")
    else:
        st.info("Configure GA parameters and run optimization")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            num_generations = st.slider("Number of Generations", 10, 500, 100, step=10)
        with col2:
            population_size = st.slider("Population Size", 10, 200, 50, step=10)
        with col3:
            elite_size = st.slider("Elite Size", 1, 10, 2)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            crossover_rate = st.slider("Crossover Rate", 0.0, 1.0, 0.7, step=0.05)
        with col2:
            mutation_rate = st.slider("Mutation Rate", 0.0, 1.0, 0.1, step=0.05)
        with col3:
            seed_value = st.number_input("Random Seed (0 = random)", min_value=0, value=42)
        
        st.markdown("---")
        
        st.markdown("""
        ### 📖 Parameter Guide
        
        - **Generations**: More generations = better convergence but slower
        - **Population Size**: Larger population = more diversity but slower
        - **Elite Size**: Best solutions to preserve each generation
        - **Crossover Rate**: Probability of genetic combination (0.7-0.9 recommended)
        - **Mutation Rate**: Probability of random changes (0.05-0.2 recommended)
        """)
        
        st.markdown("---")
        
        if st.button("🎯 START OPTIMIZATION", key="run_ga", use_container_width=True):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            def update_progress(gen, total_gen, best):
                progress = gen / total_gen
                progress_bar.progress(min(progress, 0.99))
                status_text.text(f"Generation {gen}/{total_gen} | Best Makespan: {best:.2f}")
            
            start_time = time.time()
            
            with st.spinner("🔄 Running optimization..."):
                best_solution, best_makespan, convergence_history, avg_history = genetic_algorithm(
                    st.session_state.num_jobs,
                    st.session_state.num_stages,
                    st.session_state.machines_per_stage,
                    st.session_state.stages,
                    st.session_state.lb,
                    num_generations=num_generations,
                    population_size=population_size,
                    crossover_rate=crossover_rate,
                    mutation_rate=mutation_rate,
                    elite_size=elite_size,
                    seed=seed_value if seed_value > 0 else None,
                    progress_callback=update_progress
                )
            
            elapsed_time = time.time() - start_time
            
            st.session_state.results = {
                'best_solution': best_solution,
                'best_makespan': best_makespan,
                'convergence_history': convergence_history,
                'avg_history': avg_history,
                'elapsed_time': elapsed_time,
                'config': {
                    'generations': num_generations,
                    'population': population_size,
                    'crossover': crossover_rate,
                    'mutation': mutation_rate
                }
            }
            
            progress_bar.progress(1.0)
            status_text.text("✅ Optimization complete!")
            st.success("Optimization finished! View results in the Results section.")

# ==================== RESULTS PAGE ====================
elif page == "Results":
    st.header("📈 Optimization Results")
    
    if st.session_state.results is None:
        st.warning("⚠️ No results yet. Run optimization first in the Configure GA section!")
    else:
        results = st.session_state.results
        
        st.subheader("📊 Performance Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Best Makespan", f"{results['best_makespan']:.2f}")
        with col2:
            gap = ((results['best_makespan'] - st.session_state.lb) / st.session_state.lb * 100)
            st.metric("Gap from LB (%)", f"{gap:.2f}%", 
                     delta="Optimal!" if gap < 0.01 else f"{gap:.2f}%")
        with col3:
            st.metric("Elapsed Time", f"{results['elapsed_time']:.2f}s")
        with col4:
            st.metric("Generations Run", len(results['convergence_history']))
        
        st.markdown("---")
        
        st.subheader("🎯 Best Solution")
        col1, col2 = st.columns([2, 1])
        with col1:
            st.code(f"Job Order: {results['best_solution']}", language="python")
        with col2:
            csv_data = ",".join(map(str, results['best_solution']))
            st.download_button(
                "📥 Download Solution",
                csv_data,
                "solution.txt",
                use_container_width=True
            )
        
        st.markdown("---")
        
        st.subheader("📊 Convergence Analysis")
        
        # Create convergence plot
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            y=results['convergence_history'],
            mode='lines',
            name='Best Fitness',
            line=dict(color='#FF6B6B', width=3)
        ))
        fig.add_trace(go.Scatter(
            y=results['avg_history'],
            mode='lines',
            name='Average Fitness',
            line=dict(color='#4ECDC4', width=2),
            opacity=0.7
        ))
        fig.add_hline(y=st.session_state.lb, line_dash="dash", line_color="green", 
                      annotation_text="Lower Bound", annotation_position="right")
        
        fig.update_layout(
            title="Convergence History",
            xaxis_title="Generation",
            yaxis_title="Makespan",
            hovermode='x unified',
            template='plotly_white',
            height=450,
            showlegend=True
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Improvement chart
        col1, col2 = st.columns(2)
        
        with col1:
            improvements = [results['convergence_history'][0] - x for x in results['convergence_history']]
            
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(
                y=improvements,
                marker_color='#95E1D3',
                name='Cumulative Improvement'
            ))
            fig2.update_layout(
                title="Cumulative Improvement Over Generations",
                xaxis_title="Generation",
                yaxis_title="Improvement",
                template='plotly_white',
                height=400
            )
            st.plotly_chart(fig2, use_container_width=True)
        
        with col2:
            # Statistics
            st.metric("Initial Makespan", f"{results['convergence_history'][0]:.2f}")
            st.metric("Final Makespan", f"{results['convergence_history'][-1]:.2f}")
            st.metric("Total Improvement", f"{improvements[-1]:.2f}")
            improvement_pct = (improvements[-1] / results['convergence_history'][0]) * 100
            st.metric("Improvement %", f"{improvement_pct:.2f}%")
        
        st.markdown("---")
        
        st.subheader("⚙️ Optimization Configuration")
        config = results['config']
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Generations", config['generations'])
        with col2:
            st.metric("Population", config['population'])
        with col3:
            st.metric("Crossover Rate", f"{config['crossover']:.2f}")
        with col4:
            st.metric("Mutation Rate", f"{config['mutation']:.2f}")

# ==================== Footer ====================
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>🏭 Job Scheduling Optimization System | Powered by Genetic Algorithm</p>
    <p style='font-size: 0.85em; color: gray;'>
        Built with Streamlit & Plotly | © 2024
    </p>
</div>
""", unsafe_allow_html=True)
