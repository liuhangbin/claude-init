# Rust Development Guidelines

This document contains critical information about working with Rust codebases. Follow these guidelines precisely for safe, performant systems programming.

## Core Development Rules

1. Package Management
   - Use Cargo exclusively for dependency management
   - Installation: `cargo add package`
   - Development tools: `cargo add --dev package`
   - Build: `cargo build`/`cargo build --release`
   - Run: `cargo run`
   - Test: `cargo test`

2. Code Quality
   - Follow clippy lints: `cargo clippy`
   - Format with rustfmt: `cargo fmt`
   - Use `cargo check` for fast compilation checking
   - Enable all clippy warnings in Cargo.toml
   - Use stable toolchain unless unstable features required

3. Testing Requirements
   - Unit tests in same file with `#[cfg(test)]`
   - Integration tests in `tests/` directory
   - Documentation tests in doc comments
   - Benchmarks with criterion.rs
   - Property-based testing with quickcheck/proptest

4. Safety and Performance
   - Leverage ownership system for memory safety
   - Zero-cost abstractions over runtime checks
   - Explicit error handling - no panics in libraries
   - Use iterators over manual loops
   - Minimize unsafe blocks with clear invariants

## Ownership and Borrowing

1. Ownership Patterns
   - Single ownership for unique resources
   - Reference counting (Rc/Arc) for shared ownership
   - Borrowing for temporary access
   - Move semantics by default

2. Lifetime Management
   - Use lifetime annotations for clarity
   - Prefer owned data over borrowed when possible
   - Lifetime elision rules for common patterns
   - Explicit lifetimes for complex relationships

3. Memory Safety
   - No null pointer dereferences
   - No buffer overflows
   - No use after free
   - No data races in safe code

## Type System and Traits

1. Trait Design
   - Small, focused traits over large interfaces
   - Use associated types for better type inference
   - Implement standard traits (Debug, Clone, etc.)
   - Use derive macros when possible

2. Generic Programming
   - Bounded generics with trait constraints
   - Associated types for type families
   - Higher-ranked trait bounds when needed
   - Const generics for compile-time values

3. Error Handling
   - Use `Result<T, E>` for recoverable errors
   - Custom error types implementing std::error::Error
   - The `?` operator for error propagation
   - `thiserror` crate for error boilerplate
   - `anyhow` for application-level error handling

## Async Programming

1. Async Runtime
   - Tokio for production applications
   - async-std for educational purposes
   - Choose appropriate executor for use case
   - Avoid blocking operations in async context

2. Async Patterns
   - Use `async/await` syntax consistently
   - Implement `Future` trait for custom types
   - Stream processing with `futures` crate
   - Proper cancellation handling

3. Concurrency Safety
   - `Send` and `Sync` traits for thread safety
   - Arc<Mutex<T>> for shared mutable state
   - Channels (mpsc, oneshot, broadcast) for communication
   - Async locks from tokio::sync

## Development Tools

1. Code Formatting
   - rustfmt: `cargo fmt`
   - Configuration in `rustfmt.toml`
   - Editor integration for auto-formatting
   - Consistent style across project

2. Linting and Analysis
   - clippy: `cargo clippy -- -D warnings`
   - Custom clippy configuration in `clippy.toml`
   - Documentation lints: `#![warn(missing_docs)]`
   - Unused code detection

3. Testing and Benchmarking
   - Unit tests: `cargo test`
   - Doc tests: automatically tested examples
   - Integration tests in `tests/` directory
   - Benchmarks: criterion.rs or built-in bencher

## Project Structure

```
my_project/
├── Cargo.toml              # Package configuration
├── Cargo.lock              # Dependency lockfile (commit this)
├── src/
│   ├── lib.rs              # Library root (for libraries)
│   ├── main.rs             # Binary root (for applications)
│   ├── bin/                # Additional binaries
│   └── modules/            # Module organization
├── tests/                  # Integration tests
├── benches/                # Benchmarks
├── examples/               # Example code
└── docs/                   # Additional documentation
```

## Build Configuration

1. Cargo.toml Best Practices
   - Explicit version specifications
   - Feature flags for optional functionality
   - Appropriate edition (2021 for new projects)
   - Workspace configuration for multi-crate projects

2. Feature Management
   - Default features for common use cases
   - Optional dependencies with feature gates
   - Feature documentation in README
   - Minimal feature combinations tested

3. Target Configuration
   - Cross-compilation support
   - Target-specific dependencies
   - Build scripts for complex builds
   - Custom cargo commands

## Performance Optimization

1. Zero-Cost Abstractions
   - Iterators over manual loops
   - Generic functions over dynamic dispatch
   - Compile-time computation with const fn
   - LLVM optimizations through type system

2. Memory Management
   - Stack allocation over heap when possible
   - Reuse allocations with Vec::with_capacity
   - Custom allocators for specialized use cases
   - Profile memory usage with tools

3. Profiling and Benchmarking
   - CPU profiling with perf/flamegraph
   - Memory profiling with valgrind/heaptrack
   - Benchmarking with criterion.rs
   - Continuous benchmarking in CI

## FFI and Unsafe Code

1. Foreign Function Interface
   - C ABI compatibility with extern "C"
   - Bindgen for C header automation
   - Safe wrappers around unsafe functions
   - Proper error handling across FFI boundary

2. Unsafe Code Guidelines
   - Document safety invariants clearly
   - Minimize unsafe block scope
   - Use safe abstractions over raw pointers
   - Test unsafe code thoroughly

3. Memory Layout Control
   - `#[repr(C)]` for C compatibility
   - `#[repr(packed)]` for specific layouts
   - Manual memory management when needed
   - Avoid undefined behavior

## Testing Strategies

1. Unit Testing
   - Test one function/method per test
   - Use descriptive test names
   - Assert specific behaviors
   - Mock external dependencies

2. Property-Based Testing
   - QuickCheck or Proptest for property tests
   - Generate test inputs automatically
   - Test invariants and properties
   - Shrink failing test cases

3. Integration Testing
   - Test public API boundaries
   - Real-world usage scenarios
   - External service interactions
   - End-to-end functionality

## Documentation

1. Code Documentation
   - Doc comments for all public items
   - Examples in documentation
   - Link to related functionality
   - Document panics, errors, safety

2. API Documentation
   - Clear function descriptions
   - Parameter and return value documentation
   - Usage examples and patterns
   - Version compatibility notes

3. Project Documentation
   - Comprehensive README
   - Architecture decision records
   - Contributing guidelines
   - Changelog maintenance

## Error Handling Patterns

1. Library Error Design
   - Custom error enums for specific errors
   - Error context with detailed messages
   - Conversion between error types
   - Machine and human readable errors

2. Application Error Handling
   - Early returns with `?` operator
   - Error propagation through call stack
   - User-friendly error messages
   - Logging for debugging

3. Recovery Strategies
   - Graceful degradation when possible
   - Retry logic for transient failures
   - Circuit breakers for external services
   - Timeout handling for operations

## Concurrency Patterns

1. Message Passing
   - Channels over shared memory
   - Actor-like patterns with mpsc
   - Backpressure handling
   - Graceful shutdown coordination

2. Shared State
   - Minimal shared mutable state
   - Arc<Mutex<T>> for simple cases
   - RwLock for read-heavy workloads
   - Lock-free data structures when appropriate

3. Async Concurrency
   - Spawning tasks with tokio::spawn
   - Task cancellation and timeouts
   - Resource cleanup in async context
   - Avoiding blocking in async functions

## Development Workflow

1. Code Organization
   - Modules for logical separation
   - Re-exports for clean APIs
   - Workspace for multi-crate projects
   - Feature flags for conditional compilation

2. Version Control
   - Semantic versioning for releases
   - Conventional commits for clarity
   - Git hooks for code quality
   - Cargo.lock committed for applications

3. Continuous Integration
   - Test on multiple Rust versions
   - Cross-platform testing
   - Benchmark regression detection
   - Security audit automation

## Common Patterns

1. Builder Pattern
   - Fluent interface for complex construction
   - Type-safe builder with phantom types
   - Optional and required fields
   - Validation at build time

2. Iterator Patterns
   - Custom iterators for collections
   - Lazy evaluation for performance
   - Chaining operations efficiently
   - Collecting to appropriate types

3. State Machines
   - Type-state pattern for compile-time safety
   - Enum-based state representation
   - Transition validation
   - Protocol implementation

## Security Considerations

1. Memory Safety
   - Automatic through ownership system
   - No buffer overflows in safe code
   - No use-after-free vulnerabilities
   - Bounds checking for array access

2. Cryptography
   - Use established crypto libraries
   - Constant-time operations for secrets
   - Secure random number generation
   - Key management best practices

3. Input Validation
   - Validate all external inputs
   - Sanitize user-provided data
   - Use type system for validation
   - Fail securely on invalid input

## Development Philosophy

- **Safety First**: Leverage type system for correctness
- **Performance**: Zero-cost abstractions without runtime overhead
- **Explicitness**: Clear error handling and resource management
- **Composability**: Small, focused components that work together
- **Documentation**: Self-documenting code with clear examples
- **Testing**: Comprehensive test coverage including edge cases
- **Simplicity**: Prefer simple solutions over complex abstractions

## Common Anti-Patterns

Avoid these common mistakes:
- Excessive cloning instead of borrowing
- Panic in library code (use Result instead)
- Ignoring clippy warnings
- Large, monolithic functions
- Shared mutable global state
- String for everything (use appropriate types)
- Premature optimization without profiling