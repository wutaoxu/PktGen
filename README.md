A Scapy-based GUI packet generator useful for NIC/network testing and packet-level validation.
# PktGen - Python GUI Packet Generator

[![CI/CD](https://github.com/username/pktgen/actions/workflows/ci.yml/badge.svg)](https://github.com/username/pktgen/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/username/pktgen/branch/main/graph/badge.svg)](https://codecov.io/gh/username/pktgen)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

PktGen is a Python GUI tool for constructing network packets layer by layer, with support for generating corresponding Scapy commands, packet preview, and copy functionality.

## Features

- **Protocol Support**: Ethernet, IP, TCP, UDP, HTTP, and more
- **Tunnel Protocols**: VXLAN (priority), GRE, IP-in-IP
- **Nested Tunnels**: Support up to 2 layers of tunnel nesting
- **Scapy Integration**: Automatic generation of Scapy construction commands
- **Packet Operations**: Preview, copy, and export packets
- **Zero GUI Dependencies**: Built with Tkinter (Python's built-in GUI library)

## Installation

### Prerequisites

- Python 3.8 or higher
- Git

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/username/pktgen.git
cd pktgen

# Create virtual environment
make venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
make install-dev

# Run tests
make test
```

## Usage

### Quick Start

```bash
# Run the application
python src/main.py
```

### Building Packets

1. Select protocol type from the hierarchical menu
2. Configure protocol fields
3. Add protocol to packet structure
4. Preview packet structure and hex dump
5. Copy Scapy command or packet bytes

## Development

### Project Structure

```
PktGen/
├── src/
│   ├── gui/           # Tkinter GUI layer
│   ├── core/          # Core packet building logic
│   │   ├── protocol/  # Protocol implementations
│   │   └── utils/     # Utility functions
│   └── tests/         # Test suite
├── docs/              # Documentation
└── requirements*.txt  # Dependencies
```

### Development Workflow

We follow TDD (Test-Driven Development) with strict code quality checks:

1. **Write Tests** (Red)
2. **Static Checks** (flake8, mypy, bandit)
3. **Implement** (Green)
4. **Refactor** (Keep tests passing)

### Available Make Commands

```bash
make help           # Show all available commands
make setup          # Setup development environment
make test           # Run all tests
make test-unit      # Run unit tests only
make coverage       # Generate coverage report
make format         # Format code with black and isort
make check          # Run all static checks
make lint           # Run linters
make type-check     # Run type checker
make security       # Run security checker
make clean          # Clean build artifacts
```

## Architecture

### Layered Architecture

```
GUI Layer (Tkinter)
    ↓
Controller Layer (Business Logic)
    ↓
Core Layer (Packet Building)
    ↓
Protocol Layer (Protocol Implementations)
```

### Key Components

- **PacketBuilder**: Core class for building packets
- **Protocol**: Base class for all protocols
- **TunnelProtocol**: Base class for tunnel protocols
- **TunnelManager**: Manages tunnel nesting depth
- **ScapyWrapper**: Integrates with Scapy library

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest src/tests/test_protocol/test_vxlan.py -v

# Run performance tests
pytest --benchmark
```

### Test Coverage

We aim for:
- Core modules: ≥ 90%
- Protocol modules: ≥ 85%
- GUI modules: ≥ 70%
- Utils modules: ≥ 80%

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Commit Message Format

We follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Code style (no logic change)
- `refactor`: Code refactoring
- `test`: Tests
- `chore`: Build or auxiliary tools

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- [Scapy](https://scapy.net/) - Powerful Python-based interactive packet manipulation program
- [pytest](https://pytest.org/) - Testing framework
- [Black](https://black.readthedocs.io/) - Code formatter

## Support

For questions and support, please open an issue on GitHub.
