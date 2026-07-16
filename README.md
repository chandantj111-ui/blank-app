# 🏭 Job Scheduling with Genetic Algorithm

A Streamlit web application for optimizing multi-stage job scheduling using Genetic Algorithms.

## Features

✨ **Interactive Web Interface**
- Load or create custom datasets
- Configure GA parameters easily
- Real-time convergence visualization
- Download optimized solutions

🧬 **Genetic Algorithm Implementation**
- Order Crossover (OX) for job permutations
- Swap mutation for exploration
- Elitism to preserve best solutions
- Tournament selection for parent pairs

📊 **Analysis & Visualization**
- Convergence history plots
- Improvement tracking
- Performance metrics
- Gap analysis from lower bound

## Installation

### Prerequisites
- Python 3.8+
- pip

### Setup

```bash
# Clone the repository
git clone https://github.com/chandantj111-ui/blank-app.git
cd blank-app

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

The app will open at `http://localhost:8501`

## Usage

### 1. **Home Tab**
   - Overview of the application
   - Problem description
   - GA methodology explanation

### 2. **Data Tab**
   - **Load Data**: Use sample dataset or upload custom file
   - **View Data**: Inspect loaded dataset details
   - **Create Custom**: Generate custom dataset with specified parameters

### 3. **Configure GA Tab**
   - Adjust GA parameters:
     - Number of Generations
     - Population Size
     - Crossover Rate (0.7-0.9 recommended)
     - Mutation Rate (0.05-0.2 recommended)
     - Elite Size
     - Random Seed
   - Click "START OPTIMIZATION" to run

### 4. **Results Tab**
   - **Performance Metrics**: Makespan, gap from lower bound, execution time
   - **Best Solution**: Optimal job ordering
   - **Convergence Plots**: Track algorithm progress
   - **Improvement Analysis**: Visualize optimization gains

## Problem Definition

### Multi-Stage Job Scheduling

**Given:**
- Set of jobs J = {1, 2, ..., n}
- Set of stages S = {1, 2, ..., m}
- Processing time: p[i][j] (job i on stage j)
- Setup time: s[i][j][k] (setup from job j to k on stage i)
- Machines per stage: m[i]

**Objective:**
- Find optimal job sequence to minimize **Makespan** (total completion time)

**Constraints:**
- Each job must visit all stages in order
- Each machine processes one job at a time
- No job preemption

## Algorithm Details

### Genetic Algorithm Parameters

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| Generations | 100 | 10-500 | Number of iterations |
| Population Size | 50 | 10-200 | Number of chromosomes |
| Crossover Rate | 0.7 | 0.0-1.0 | Probability of genetic combination |
| Mutation Rate | 0.1 | 0.0-1.0 | Probability of random change |
| Elite Size | 2 | 1-10 | Best solutions preserved |

### Operations

**Encoding**: Permutation of job IDs
- Example: [2, 0, 3, 1, 4] represents job order

**Crossover**: Order Crossover (OX)
- Combines two parent solutions
- Preserves job order validity

**Mutation**: Swap Mutation
- Randomly exchanges two jobs
- Maintains permutation property

**Selection**: Tournament Selection
- Selects best from random pairs
- Balances exploration and exploitation

## Results Interpretation

### Key Metrics

- **Best Makespan**: Minimum completion time found
- **Gap from LB**: How close solution is to theoretical lower bound
- **Elapsed Time**: Computation duration
- **Convergence**: Improvement over generations

### Example Output

```
Best Makespan: 87.50
Gap from LB: 2.34%
Elapsed Time: 4.23s
Generations Run: 87
Job Order: [2, 0, 3, 1, 4]
```

## Customization

### Modify GA Operators

Edit these functions in `app.py`:

```python
def crossover(parent1, parent2):
    # Implement different crossover (e.g., PMX, CX)
    pass

def mutation(chromosome, mutation_rate):
    # Implement different mutation (e.g., inversion, insertion)
    pass
```

### Add New Problem Features

- Machine availability windows
- Due dates for jobs
- Resource constraints
- Multi-objective optimization

## Performance Tips

1. **For Larger Problems (>20 jobs)**:
   - Increase population size to 100-200
   - Run 200-500 generations
   - Use mutation rate 0.15-0.25

2. **For Quick Results**:
   - Use smaller population (30-50)
   - Lower generations (50-100)
   - Higher mutation rate (0.1-0.15)

3. **Fine-tuning**:
   - Experiment with seed values
   - Try multiple runs
   - Compare different parameter combinations

## File Structure

```
blank-app/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Dependencies

- **streamlit**: Web framework
- **pandas**: Data manipulation
- **numpy**: Numerical computations
- **plotly**: Interactive visualizations

## Deployment

### Deploy to Streamlit Cloud

1. Push code to GitHub
2. Go to [streamlit.io/cloud](https://streamlit.io/cloud)
3. Create new app from repository
4. Select `app.py` as main file
5. Deploy!

### Deploy to Other Platforms

- **Heroku**: Use Procfile and buildpacks
- **Docker**: Create container with Python 3.8+
- **AWS/GCP**: Use cloud run services

## License

Apache License 2.0 - See LICENSE file

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Open Pull Request

## References

- **Genetic Algorithms**: Holland, J. H. (1975)
- **Job Scheduling**: Pinedo, M. (2016) - "Scheduling: Theory, Algorithms, and Systems"
- **GA Operations**: Larranaga, P., et al. (1999) - "Genetic Algorithms for the Traveling Salesman Problem"

## Contact

For questions or suggestions, open an issue on GitHub.

---

**Built with ❤️ using Streamlit & Python**
