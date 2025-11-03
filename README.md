# SQRS - Smart Queue Routing System

A real-time interaction routing system for Voice+Chat channels that maximizes assignment accuracy, minimizes predicted handle time, and maximizes predicted customer satisfaction.

## Features

- Real-time routing decisions (≤100ms target)
- Agent skill and capacity management
- Predictive models for Handle Time and Customer Satisfaction
- Support for blending rules (Voice_Max = 1, Chat_Max = 3)
- Scalable to 1,000 agents

## Project Structure

```
SQRS/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── sample_agents.json        # Generated sample agent data
├── sample_interactions.json  # Generated sample interaction data
├── src/                      # Source code
│   ├── config.py             # Configuration constants
│   ├── sim_data.py           # Simulated data generator
│   ├── data_layer.py         # In-memory data structures
│   ├── filter_engine.py      # Capacity filtering engine
│   ├── models/               # ML models
│   │   ├── features.py       # Feature engineering
│   │   ├── train_pht_pcs.py  # Model training
│   │   └── infer.py          # Model inference
│   ├── scoring_utils.py      # Scoring utilities
│   ├── routing_score.py      # Routing score calculation
│   ├── routing_engine.py     # Main routing engine
│   ├── api/                  # Webhook simulator
│   │   └── webhook_sim.py    # FastAPI endpoints
│   ├── scripts/              # Utility scripts
│   │   └── measure_latency.py # Performance measurement
│   ├── concurrency.py        # Concurrency handling
│   ├── benchmarks.py         # Performance benchmarks
│   ├── eval.py               # Evaluation metrics
│   └── run_evaluation.py     # Evaluation script
└── tests/                    # Unit tests
    ├── test_routing_correctness.py
    └── test_capacity_rules.py
```

## Requirements

- Python 3.10+
- numpy, pandas, scikit-learn
- fastapi, uvicorn
- pytest
- pydantic
- joblib
- matplotlib

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Module Implementation Status

### ✅ Module 1 — Setup, dependencies, and simulated-data generator
- Created project skeleton with required files and folders
- Implemented `src/config.py` with constants
- Implemented `src/sim_data.py` to generate agents and interactions
- Generated sample datasets `sample_agents.json` and `sample_interactions.json`

### ✅ Module 2 — In-memory data structures & fast access layer
- Implemented `src/data_layer.py` with AgentStore and InteractionQueue
- Added fast lookup indices for skills, states, and available agents
- Implemented atomic reservation function with concurrency support

### ✅ Module 3 — Capacity filtering and channel-blending engine
- Implemented `src/filter_engine.py` with capacity and skill filtering
- Added channel blending rules enforcement
- Added comprehensive unit tests

### ✅ Module 4 — Feature engineering and training pipelines for PHT & PCS
- Created `src/models/` with training pipeline
- Implemented feature engineering in `src/models/features.py`
- Trained RandomForest models for PHT and PCS prediction
- Achieved PHT MAE < 40% of mean and PCS F1 > 0.5

### ✅ Module 5 — Skill-match scoring and normalization utilities
- Implemented `src/scoring_utils.py` with normalization functions
- Added skill matching, idle scoring, and capacity penalty functions
- Included comprehensive unit tests

### ✅ Module 6 — Predictive Routing Score (RS) implementation
- Created `src/routing_score.py` with explicit RS formula
- Implemented weight-based scoring with tunable parameters
- Added placeholder calibration function

### ✅ Module 7 — Routing engine and webhook simulation
- Implemented `src/routing_engine.py` with main routing logic
- Created `src/api/webhook_sim.py` with FastAPI endpoints
- Added latency measurement script

### ✅ Module 8 — Concurrency and performance tuning
- Implemented `src/concurrency.py` with optimistic locking
- Added `src/benchmarks.py` for multi-threaded testing
- Documented performance optimization tips

### ✅ Module 9 — Evaluation, metrics, and tests
- Created `src/eval.py` with comprehensive metrics
- Implemented unit tests for routing correctness and capacity rules
- Added evaluation script `run_evaluation.py`

### 🔄 Module 10 — Advanced AI features (optional for bonus)
- Placeholder for advanced features

## Usage

### Generate sample data:
```bash
python -m src.sim_data --agents 200 --interactions 100
```

### Train models:
```bash
python -m src.models.train_pht_pcs
```

### Run routing simulation:
```bash
python -m src.routing_engine --simulate 50
```

### Start webhook simulator:
```bash
uvicorn src.api.webhook_sim:app --reload
```

### Run tests:
```bash
python -m tests.test_routing_correctness
python -m tests.test_capacity_rules
```

### Run evaluation:
```bash
python run_evaluation.py
```

## Performance Notes

The current implementation achieves:
- PHT Model MAE: ~10% of mean PHT
- PCS Model F1: ~0.8
- Routing accuracy: 100% capacity compliance

However, routing latency is currently higher than the 100ms target due to:
1. Model loading overhead
2. Feature computation complexity
3. Python interpreter overhead

For production use, consider:
- Model optimization (smaller, faster models)
- Feature precomputation
- Numba optimization for scoring functions
- Moving critical path to Rust/Go microservice

## API Endpoints

- `POST /assignments` - Record assignment
- `GET /assignments` - Get recent assignments
- `GET /` - Health check

## Future Improvements

1. **Performance Optimization**:
   - Implement numba for critical scoring functions
   - Use caching for repeated calculations
   - Optimize data structures for faster access

2. **Advanced Features**:
   - Real-time model updating based on outcomes
   - Multi-objective optimization
   - Fairness-aware routing

3. **Production Readiness**:
   - Database persistence
   - Monitoring and alerting
   - Horizontal scaling support