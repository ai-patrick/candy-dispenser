# Candy Dispenser - Array-Based Stack Implementation

A visual demonstration of a fixed-capacity array-based stack using a candy dispenser metaphor. Built with Python and Tkinter for the Design and Analysis of Algorithms course (Chapter 6: Stacks).

## Features

- **Array-Based Stack Implementation**: True fixed-capacity array with explicit TOP index management
- **Five Stack Operations**: PUSH, POP, TOP, LEN, IS_EMPTY with full error handling
- **Animated Visualization**: Mechanical spring compression/expansion, platform movement, candy dispensing
- **Array Visualization**: Real-time display of underlying array structure with TOP pointer
- **Operation Logging**: Chronological log with timestamps and color-coded messages
- **Keyboard Shortcuts**: Quick access to all operations
- **Responsive Design**: Adapts to window resizing (dispenser scales to fit canvas)

## Requirements

- Python 3.7+
- Tkinter (included with standard Python installation on Windows/macOS)
- **On Linux**: `sudo apt install python3-tk` (or equivalent for your distribution)

## Running the Application

```bash
# Launch the GUI application
python3 candy_dispenser.py

# Run tests and exit
python3 candy_dispenser.py --test
```

## Controls

| Operation | Button | Keyboard Shortcut | Description |
|-----------|--------|-------------------|-------------|
| **PUSH** | Green | `Ctrl+P` | Add a new random candy to the stack |
| **POP** | Red | `Ctrl+O` | Remove and dispense the top candy |
| **TOP** | Blue | `Ctrl+T` | Peek at the top candy without removing |
| **LEN** | Orange | `Ctrl+L` | Display current stack size and capacity |
| **IS EMPTY** | Gray | `Ctrl+E` | Check if stack is empty |

## Stack Implementation Details

The `ArrayStack` class implements a true array-based stack:

```python
class ArrayStack:
    def __init__(self, capacity=10):
        self._array = [None] * capacity  # Fixed-size array
        self._top = -1                    # TOP index (-1 = empty)
        self._size = 0                    # Current element count
        self._capacity = capacity         # Maximum capacity

    def push(self, item):
        if self.is_full():
            raise StackOverflowError("Stack is full")
        self._top += 1
        self._array[self._top] = item
        self._size += 1

    def pop(self):
        if self.is_empty():
            raise StackUnderflowError("Stack is empty")
        item = self._array[self._top]
        self._array[self._top] = None
        self._top -= 1
        self._size -= 1
        return item

    def top(self):
        if self.is_empty():
            raise StackEmptyError("Stack is empty")
        return self._array[self._top]

    def __len__(self):
        return self._size

    def is_empty(self):
        return self._top == -1
```

**Key Points:**
- Uses a fixed-size Python list as the underlying array (not dynamic `append()`/`pop()`)
- Explicitly manages `_top` index
- Raises custom exceptions for overflow/underflow
- Provides `get_array_snapshot()` for visualization

## Architecture (Single File)

The entire project is contained in `candy_dispenser.py` with these sections:

1. **Settings** - All constants (colors, dimensions, animation timing, UI layout)
2. **ArrayStack** - Exceptions + fixed-capacity array stack (no Tkinter)
3. **Candy** - Candy data class with 3 drawing styles + factory
4. **SpringPlatform** - Spring height is single source of truth; platform sits on spring
5. **Drawing** - Dispenser (walls, floor, outlet, spring, platform, candies) + Array visualization
6. **The Window** - Buttons, info panel, top candy panel, operation log, keyboard shortcuts
7. **main()** - Entry point, runs tests if `--test` flag present
8. **Tests** - Compact `run_tests()` covering stack operations, candy generation, animation calculations, drawing, alignment, resize, exceptions, and full roundtrip

## Testing

```bash
# Run test suite (headless)
python3 candy_dispenser.py --test

# With xvfb-run for CI environments:
xvfb-run -a python3 candy_dispenser.py --test
```

Test coverage:
- ArrayStack push/pop/top/len, LIFO order, overflow/underflow errors
- Candy generation and properties
- Animation calculations (spring/platform/candy coordinates)
- Dispenser drawing and candy stacking (candies touch)
- Spring-platform alignment
- Resize handling
- Zero callback exceptions during random operations
- Full fill/overflow/drain/underflow roundtrip

## Manual Test Sequence

1. Launch application → Empty dispenser, spring extended, platform at bottom
2. Click **IS EMPTY** → Shows "Dispenser is empty"
3. Click **LEN** → Shows "Size: 0/10, Available: 10"
4. Click **POP** → Shows "Stack underflow!" error
5. Click **PUSH** 5 times → Candies stack, spring compresses, platform moves down
6. Click **TOP** → Shows top candy details without removing
7. Verify array visualization shows filled slots 0-4 with TOP at 4
8. Click **POP** twice → Two candies dispense upward, spring expands
9. Continue **PUSH** until full (10 candies)
10. Click **PUSH** again → Shows "Stack overflow!" error
11. Click **POP** until empty → All candies dispensed
12. Click **POP** again → Shows "Stack underflow!" error

## Error Handling

All operations are protected against invalid states:
- **StackOverflowError**: PUSH on full stack (capacity 10)
- **StackUnderflowError**: POP on empty stack
- **StackEmptyError**: TOP on empty stack
- GUI never freezes during animations
- Buttons disabled during animations to prevent race conditions
- Window resizing handled gracefully

## Educational Value

This implementation demonstrates:
1. **Array-based Stack**: Fixed memory allocation, explicit index management
2. **Time Complexity**: O(1) for all operations (push, pop, top, len, isEmpty)
3. **Space Complexity**: O(n) where n = capacity
4. **Error Conditions**: Overflow/underflow handling
5. **Visualization**: Physical metaphor for abstract data structure
6. **Animation**: Real-time state synchronization
7. **Responsive Design**: Coordinate scaling for different window sizes

## License

Educational project for Design and Analysis of Algorithms coursework.