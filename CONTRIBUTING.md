# Contributing to Redis Cluster Hash Tag Optimization Benchmark

Thank you for your interest in contributing! This project aims to help developers understand and benchmark Redis Cluster hash tag optimization.

## How to Contribute

### Reporting Issues

If you encounter any problems:

1. Check if the issue already exists in the [Issues](../../issues) section
2. If not, create a new issue with:
   - Clear description of the problem
   - Steps to reproduce
   - Expected vs actual behavior
   - Your environment (OS, Docker version, etc.)
   - Relevant logs or error messages

### Suggesting Enhancements

We welcome suggestions for:

- Additional benchmark scenarios
- Support for other Redis versions
- Improved documentation
- Performance optimizations
- New features

Please open an issue to discuss your ideas before implementing major changes.

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/your-feature-name`
3. **Make your changes**:
   - Follow existing code style
   - Add comments where necessary
   - Update documentation if needed
4. **Test your changes**:
   - Run the full benchmark suite
   - Verify all scripts work correctly
   - Test on a clean environment
5. **Commit your changes**: Use clear, descriptive commit messages
6. **Push to your fork**: `git push origin feature/your-feature-name`
7. **Open a Pull Request**: Describe your changes and their purpose

### Code Style

- **Shell scripts**: Follow existing conventions, use meaningful variable names
- **Python scripts**: Follow PEP 8 style guide
- **Documentation**: Use clear, concise language with examples

### Testing

Before submitting a PR, please:

1. Test with both Redis 7.2 and 8.4 clusters
2. Verify benchmarks run successfully
3. Check that documentation is accurate
4. Ensure scripts handle errors gracefully

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/redis-cluster-hashtag-benchmark.git
cd redis-cluster-hashtag-benchmark

# Start clusters for testing
bash scripts/up.sh && sleep 5 && bash scripts/create_clusters.sh

# Make your changes and test
bash scripts/run_full_benchmark.sh 1000 1000

# Clean up
bash scripts/down.sh
```

## Areas for Contribution

We especially welcome contributions in these areas:

- **Additional Redis versions**: Support for Redis 8.0, 8.0, etc.
- **More realistic workloads**: Different key patterns, data sizes
- **Performance analysis**: Graphs, charts, detailed analysis
- **Documentation**: Tutorials, examples, use cases
- **CI/CD**: Automated testing, GitHub Actions
- **Error handling**: Better error messages, validation
- **Cross-platform support**: Windows, macOS, Linux testing

## Questions?

Feel free to open an issue for any questions about contributing!

## Code of Conduct

Please be respectful and constructive in all interactions. We're all here to learn and improve Redis Cluster performance together.

