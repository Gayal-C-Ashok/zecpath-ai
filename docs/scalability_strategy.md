# Scalability Strategy

## Performance Improvements
- Use smaller embedding models such as all-MiniLM-L6-v2.
- Cache model loading with a singleton pattern.
- Use batch processing for multiple resumes.
- Add Redis caching for repeated JD lookups.

## Infrastructure
- Kubernetes auto-scaling based on queue depth.
- Application Load Balancer for horizontal scaling.
- Isolate each AI module behind its own service.

## Load Targets
- 100 concurrent users -> average response under 1s.
- 500 concurrent users -> average response under 2s.
