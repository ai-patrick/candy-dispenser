"""
Candy Dispenser - Array-Based Stack Implementation
====================================================

A visual demonstration of a fixed-capacity array-based stack using a candy dispenser metaphor.
Built with Python and Tkinter for Design and Analysis of Algorithms (Chapter 6: Stacks).

HOW TO RUN:
  python3 candy_dispenser.py                    # Launch the GUI application
  python3 candy_dispenser.py --test             # Run self-tests and exit

LINUX NOTE:
  If Tkinter is missing: sudo apt install python3-tk

CONTROLS:
  Mouse:    Click the 5 operation buttons (Push, Pop, Top, Len, Is Empty)
  Keyboard: Ctrl+P (Push), Ctrl+O (Pop), Ctrl+T (Top), Ctrl+L (Len), Ctrl+E (Is Empty)

STACK OPERATIONS:
  Push  - Add a random candy to the top of the stack (fails if full)
  Pop   - Remove and dispense the top candy (fails if empty)
  Top   - Peek at the top candy without removing it
  Len   - Show current size, capacity, and available slots
  Is Empty - Check if the stack is empty

ARCHITECTURE:
  1. Settings        - All constants used by the program
  2. ArrayStack      - Exceptions + fixed-capacity array stack (no Tkinter)
  3. Candy           - Candy data class with 3 drawing styles + factory
  4. SpringPlatform  - Spring height is single source of truth; platform sits on spring
  5. Drawing         - Dispenser (walls, floor, outlet, spring, platform, candies) + Array viz
  6. The Window      - Buttons, info panel, top candy panel, operation log, keyboard shortcuts
  7. main()          - Entry point, runs tests if --test flag present
"""

import sys
import random
import datetime
from dataclasses import dataclass, field
from typing import Any, List, Optional, Callable

try:
    import tkinter as tk
    from tkinter import font as tkfont
except ImportError:
    print("Error: Tkinter not available. On Linux: sudo apt install python3-tk", file=sys.stderr)
    sys.exit(1)


# ======================================================================
# 1. SETTINGS - only constants actually used
# ======================================================================

# Window
WINDOW_WIDTH, WINDOW_HEIGHT = 1200, 800
MIN_WIDTH, MIN_HEIGHT = 1000, 700
WINDOW_TITLE = "Candy Dispenser - Array-Based Stack Implementation"

# Colors
COLORS = {
    "background": "#F5F0E2", "text": "#3E2723", "border": "#8D6E63",
    "spring": "#9E9E9E", "platform": "#5D4037", "dispenser_wall": "#6D4C41",
    "array_filled": "#4CAF50", "array_empty": "#E0E0E0", "array_top": "#E65100",
    "log_bg": "#FFFFFF", "success": "#2E7D32", "error": "#C62828", "info": "#1565C0",
}

CANDY_COLORS = ["#E53935", "#1E88E5", "#43A047", "#FDD835", "#8E24AA", "#FB8C00", "#EC407A", "#00ACC1"]
MAX_CAPACITY = 10

# Dispenser geometry (design space: 600x620)
DISPENSER_CENTER_X, DISPENSER_TOP_Y, DISPENSER_WIDTH, DISPENSER_HEIGHT = 300, 50, 280, 520
WALL_THICKNESS, GLASS_PADDING = 6, 10
OUTLET_HEIGHT, OUTLET_WIDTH = 30, 50
DESIGN_WIDTH, DESIGN_HEIGHT = 600, 620

# Font
FONT = "Segoe UI" if sys.platform == "win32" else "Helvetica" if sys.platform == "darwin" else "TkDefaultFont"

# Candy
CANDY_SIZE = 22
CANDY_SHAPES = ["circle", "oval", "rectangle"]
CANDY_BORDER_WIDTH, CANDY_BORDER_COLOR = 2, "#3E2723"

# Spring (design space)
SPRING_COILS, SPRING_WIDTH, SPRING_MAX_HEIGHT = 16, 50, DISPENSER_HEIGHT - GLASS_PADDING
SPRING_MIN_HEIGHT, SPRING_CENTER_X, SPRING_WIRE_WIDTH = 40, 300, 2

# Platform
PLATFORM_HEIGHT, PLATFORM_WIDTH = 16, 220

# Animation
SPRING_ANIM_MS, SETTLE_ANIM_MS, DISPENSE_ANIM_MS = 350, 150, 350
ANIM_STEPS = 20

# UI Layout
UI_INFO_WIDTH = 280
UI_PADDING, UI_BUTTON_SPACING = 12, 8
UI_SECTION_SPACING, UI_HEADER_FONT_SIZE = 12, 16
UI_CONTENT_FONT_SIZE, UI_BUTTON_FONT_SIZE, UI_LOG_FONT_SIZE = 11, 10, 10
UI_LOG_MAX = 100

# Array visualization
SLOT_WIDTH, SLOT_HEIGHT, SLOT_SPACING = 32, 36, 4
LABEL_FONT_SIZE, VALUE_FONT_SIZE, TOP_MARKER_SIZE = 9, 11, 7

# Derived constants
GLASS_BOTTOM = DISPENSER_TOP_Y + DISPENSER_HEIGHT - GLASS_PADDING

# Display names
COLOR_NAMES = {"#E53935": "Red", "#1E88E5": "Blue", "#43A047": "Green",
               "#FDD835": "Yellow", "#8E24AA": "Purple", "#FB8C00": "Orange",
               "#EC407A": "Pink", "#00ACC1": "Cyan"}
SHAPE_NAMES = {"circle": "Circular", "oval": "Oval", "rectangle": "Rectangular"}


# ======================================================================
# 2. ARRAYSTACK - exceptions and ArrayStack class (no Tkinter)
# ======================================================================

class StackOverflowError(Exception):
    """Raised when pushing to a full stack."""
    pass

class StackUnderflowError(Exception):
    """Raised when popping from an empty stack."""
    pass

class StackEmptyError(Exception):
    """Raised when accessing top of an empty stack."""
    pass


class ArrayStack:
    """
    Fixed-capacity array-based Stack.
    
    _array = [None] * capacity  (fixed-size array)
    _top = -1                    (TOP index, -1 = empty)
    size = _top + 1              (current element count)
    """
    
    def __init__(self, capacity: int = MAX_CAPACITY):
        if capacity <= 0:
            raise ValueError("Capacity must be positive")
        self._capacity = capacity
        self._array: List[Optional[Any]] = [None] * capacity
        self._top = -1
    
    @property
    def capacity(self) -> int:
        return self._capacity
    
    @property
    def size(self) -> int:
        return self._top + 1
    
    @property
    def top_index(self) -> int:
        return self._top
    
    def is_empty(self) -> bool:
        return self._top == -1
    
    def is_full(self) -> bool:
        return self._top + 1 == self._capacity
    
    def available_slots(self) -> int:
        return self._capacity - (self._top + 1)
    
    def push(self, item: Any) -> None:
        if self.is_full():
            raise StackOverflowError(f"Cannot push: Stack is full (capacity: {self._capacity})")
        self._top += 1
        self._array[self._top] = item
    
    def pop(self) -> Any:
        if self.is_empty():
            raise StackUnderflowError("Cannot pop: Stack is empty (underflow)")
        item = self._array[self._top]
        self._array[self._top] = None
        self._top -= 1
        return item
    
    def top(self) -> Any:
        if self.is_empty():
            raise StackEmptyError("Cannot access top: Stack is empty")
        return self._array[self._top]
    
    def __len__(self) -> int:
        return self._top + 1
    
    def get_array_snapshot(self) -> List[Optional[Any]]:
        """Copy of internal array for visualization (all positions)."""
        return self._array.copy()
    
    def get_stack_contents(self) -> List[Any]:
        """Stack contents from bottom (index 0) to top (index size-1)."""
        if self.is_empty():
            return []
        return self._array[:self._top + 1]


# ======================================================================
# 3. CANDY - Candy class with 3 drawing styles + factory
# ======================================================================

@dataclass
class Candy:
    shape: str
    color: str
    size: int = field(default=CANDY_SIZE)
    
    def __post_init__(self):
        if self.shape not in CANDY_SHAPES:
            raise ValueError(f"Bad shape: {self.shape}")
        if not (self.color.startswith('#') and len(self.color) == 7):
            raise ValueError(f"Bad color: {self.color}")
    
    def display(self) -> str:
        return f"{COLOR_NAMES.get(self.color.upper(), 'Custom')} {SHAPE_NAMES.get(self.shape, self.shape)} Candy"
    
    def short(self) -> str:
        return f"{COLOR_NAMES.get(self.color.upper(), 'Unknown')} {self.shape.capitalize()}"
    
    def coords(self, cx: float, cy: float) -> List[tuple]:
        """Return list of coordinate tuples for the shape centered at (cx, cy)."""
        h = self.size // 2
        if self.shape == "circle":
            return [(cx - h, cy - h, cx + h, cy + h)]
        if self.shape == "oval":
            return [(cx - h - 4, cy - h + 4, cx + h + 4, cy + h - 4)]
        if self.shape == "rectangle":
            return [(cx - h, cy - h + 2), (cx + h, cy - h + 2), 
                    (cx + h, cy + h - 2), (cx - h, cy + h - 2)]
        return [(cx - h, cy - h, cx + h, cy + h)]
    
    def draw(self, canvas: tk.Canvas, cx: float, cy: float, 
             border_color: str = CANDY_BORDER_COLOR, border_width: int = CANDY_BORDER_WIDTH) -> int:
        """Draw the candy on canvas at (cx, cy). Return item ID."""
        coords = self.coords(cx, cy)
        if self.shape in ("circle", "oval"):
            return canvas.create_oval(*coords[0], fill=self.color, outline=border_color, width=border_width)
        flat = []
        for p in coords:
            flat.extend(p)
        return canvas.create_polygon(flat, fill=self.color, outline=border_color, width=border_width)


class CandyFactory:
    """Generates random candies."""
    
    def __init__(self, seed: Optional[int] = None):
        self._rng = random.Random(seed)
    
    def random(self) -> Candy:
        return Candy(self._rng.choice(CANDY_SHAPES), self._rng.choice(CANDY_COLORS), CANDY_SIZE)
    
    def seq(self, n: int) -> List[Candy]:
        return [self.random() for _ in range(n)]


_candy_factory = CandyFactory()
def make_random_candy() -> Candy:
    return _candy_factory.random()


# ======================================================================
# 4. SPRING & PLATFORM - Spring height is single source of truth
# ======================================================================

class SpringPlatform:
    """
    Spring height is the single source of truth.
    Platform top = GLASS_BOTTOM - spring_height.
    Candy i center = platform_top - (i + 0.5) * CANDY_SIZE.
    All calculations in DESIGN SPACE coordinates.
    """
    
    def __init__(self, canvas: tk.Canvas, redraw_callback: Callable):
        self.canvas = canvas
        self.redraw = redraw_callback
        
        # Animation state
        self._is_animating = False
        self._animation_id = None
        self._animation_callback = None
        
        # Spring state (design space) - single source of truth
        self._spring_start_height = SPRING_MAX_HEIGHT
        self._spring_target_height = SPRING_MAX_HEIGHT
        self._spring_current_height = SPRING_MAX_HEIGHT
        
        # Dispensing candy animation
        self._dispensing_candy = None
        self._dispensing_x = self._dispensing_y = None
        self._dispensing_item = None
        
        # Canvas item IDs
        self.spring_items = []
        self.platform_items = []
    
    @property
    def animating(self) -> bool:
        return self._is_animating
    
    # --- Coordinate calculations (all in design space) ---
    
    def spring_height_for_stack(self, stack_size: int) -> float:
        """Spring height = max_height - n * CANDY_SIZE (clamped to min_height)."""
        h = SPRING_MAX_HEIGHT - stack_size * CANDY_SIZE
        return max(SPRING_MIN_HEIGHT, h)
    
    def platform_top_y(self, spring_height: Optional[float] = None) -> float:
        """Platform top Y = glass_bottom - spring_height."""
        if spring_height is None:
            spring_height = self._spring_current_height
        return GLASS_BOTTOM - spring_height
    
    def candy_center_y(self, index: int, spring_height: Optional[float] = None) -> float:
        """Candy i (0=bottom) center Y = platform_top - (i + 0.5) * CANDY_SIZE."""
        platform_top = self.platform_top_y(spring_height)
        return platform_top - (index + 0.5) * CANDY_SIZE
    
    # --- Easing functions ---
    
    @staticmethod
    def _ease_out_cubic(t: float) -> float:
        return 1 - (1 - t) ** 3
    
    @staticmethod
    def _ease_in_out_cubic(t: float) -> float:
        return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2
    
    # --- State setters ---
    
    def set_initial_state(self, stack_size: int) -> None:
        h = self.spring_height_for_stack(stack_size)
        self._spring_current_height = h
        self._spring_start_height = h
        self._spring_target_height = h
    
    # --- Animation helper ---
    
    def _animate(self, duration: int, easing, on_step: Callable[[float], None], on_done: Optional[Callable] = None) -> None:
        """Generic animation loop: calls on_step(progress) each frame, then on_done()."""
        if self._is_animating:
            return
        self._is_animating = True
        self._animation_callback = on_done
        steps = ANIM_STEPS
        step_duration = duration / steps
        
        def animate_step(step: int):
            if not self._is_animating:
                return
            if step > steps:
                self._is_animating = False
                self.redraw()
                if self._animation_callback:
                    self._animation_callback()
                return
            progress = step / steps
            eased = easing(progress)
            on_step(eased)
            self.redraw()
            self._animation_id = self.canvas.after(int(step_duration), lambda: animate_step(step + 1))
        
        animate_step(0)
    
    # --- Animations ---
    
    def animate_spring_to_stack(self, stack_size: int, callback: Optional[Callable] = None, duration: Optional[int] = None) -> None:
        """Animate spring to match stack size. Platform and candies follow."""
        if duration is None:
            duration = SPRING_ANIM_MS
        target_height = self.spring_height_for_stack(stack_size)
        self._spring_start_height = self._spring_current_height
        self._spring_target_height = target_height
        
        def on_step(eased):
            self._spring_current_height = self._spring_start_height + (self._spring_target_height - self._spring_start_height) * eased
        
        self._animate(duration, self._ease_out_cubic, on_step, callback)
    
    def animate_push(self, stack_size: int, callback: Optional[Callable] = None) -> None:
        """Animate push: spring compresses, then brief settle pause."""
        def on_spring_done():
            self._is_animating = True
            self.canvas.after(SETTLE_ANIM_MS, lambda: self._finish_settle(callback))
        self.animate_spring_to_stack(stack_size, on_spring_done)
    
    def _finish_settle(self, callback: Optional[Callable]) -> None:
        self._is_animating = False
        self.redraw()
        if callback:
            callback()
    
    def animate_pop(self, candy: Candy, new_stack_size: int, callback: Optional[Callable] = None) -> None:
        """Animate pop: top candy leaves upward, then spring expands."""
        # Start: top candy center (index = new_stack_size before pop)
        self._dispensing_candy = candy
        self._dispensing_x = DISPENSER_CENTER_X
        self._dispensing_y = self.candy_center_y(new_stack_size)
        
        # End: top of dispenser (above glass)
        outlet_x = DISPENSER_CENTER_X
        outlet_y = DISPENSER_TOP_Y - 20
        
        def on_step(eased):
            self._dispensing_x += (outlet_x - self._dispensing_x) * eased
            self._dispensing_y += (outlet_y - self._dispensing_y) * eased
        
        def on_done():
            self._dispensing_candy = None
            self._dispensing_item = None
            self.redraw()
            self.animate_spring_to_stack(new_stack_size, callback)
        
        self._animate(DISPENSE_ANIM_MS, self._ease_in_out_cubic, on_step, on_done)
    
    def stop_animation(self) -> None:
        if self._animation_id:
            self.canvas.after_cancel(self._animation_id)
            self._animation_id = None
        self._is_animating = False
        self._animation_callback = None
    
    # --- Drawing ---
    
    def draw_spring(self, scale: float, offset_x: float) -> None:
        for item in self.spring_items:
            try:
                self.canvas.delete(item)
            except tk.TclError:
                pass
        self.spring_items = []
        
        top = self.platform_top_y()
        height = self._spring_current_height
        if height <= 0:
            return
        
        coil_spacing = height / (SPRING_COILS - 1)
        half_width = SPRING_WIDTH / 2
        
        points = []
        for i in range(SPRING_COILS):
            y = top + i * coil_spacing
            x = SPRING_CENTER_X - half_width if i % 2 == 0 else SPRING_CENTER_X + half_width
            points.append((x, y))
        
        wire_thickness = max(1, int(SPRING_WIRE_WIDTH * scale))
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            item = self.canvas.create_line(
                offset_x + x1 * scale, y1 * scale,
                offset_x + x2 * scale, y2 * scale,
                fill=COLORS["spring"], width=wire_thickness,
                capstyle=tk.ROUND, smooth=True
            )
            self.spring_items.append(item)
    
    def draw_platform(self, scale: float, offset_x: float) -> None:
        for item in self.platform_items:
            try:
                self.canvas.delete(item)
            except tk.TclError:
                pass
        self.platform_items = []
        
        top = self.platform_top_y()
        x1 = offset_x + (DISPENSER_CENTER_X - PLATFORM_WIDTH / 2) * scale
        y1 = top * scale
        x2 = offset_x + (DISPENSER_CENTER_X + PLATFORM_WIDTH / 2) * scale
        y2 = (top + PLATFORM_HEIGHT) * scale
        
        item = self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=COLORS["platform"], outline=COLORS["border"], width=max(1, int(scale))
        )
        self.platform_items.append(item)
    
    def draw_dispensing_candy(self, scale: float, offset_x: float) -> None:
        if self._dispensing_candy:
            if self._dispensing_item:
                try:
                    self.canvas.delete(self._dispensing_item)
                except tk.TclError:
                    pass
            border_width = max(1, int(CANDY_BORDER_WIDTH * scale))
            self._dispensing_item = self._dispensing_candy.draw(
                self.canvas, offset_x + self._dispensing_x * scale, self._dispensing_y * scale,
                CANDY_BORDER_COLOR, border_width
            )


# ======================================================================
# 5. DRAWING - Dispenser and Array Visualization
# ======================================================================

class DispenserDrawer:
    """Draws dispenser: walls, floor, outlet, spring, platform, candies."""
    
    def __init__(self, canvas: tk.Canvas, spring_platform: Optional[SpringPlatform]):
        self.canvas = canvas
        self.spring = spring_platform
        self.candies: List[Candy] = []
        self.candy_items: List[int] = []
        self.canvas_width = self.canvas_height = 600
        self.scale = 1.0
        self.offset_x = 0.0
    
    def _update_scale(self) -> None:
        if self.canvas_width <= 0 or self.canvas_height <= 0:
            self.scale = 1.0
            self.offset_x = 0.0
            return
        s = min(self.canvas_width / DESIGN_WIDTH, self.canvas_height / DESIGN_HEIGHT)
        self.scale = s
        self.offset_x = (self.canvas_width - DESIGN_WIDTH * s) / 2
    
    def set_size(self, w: int, h: int) -> None:
        self.canvas_width, self.canvas_height = w, h
        self._update_scale()
    
    def set_candies(self, candies: List[Candy]) -> None:
        self.candies = candies
    
    def clear_candy_items(self) -> None:
        for item in self.candy_items:
            try:
                self.canvas.delete(item)
            except tk.TclError:
                pass
        self.candy_items = []
    
    def draw_background(self) -> None:
        self.canvas.delete("all")
        
        xc, yt, w, h = DISPENSER_CENTER_X, DISPENSER_TOP_Y, DISPENSER_WIDTH, DISPENSER_HEIGHT
        wt, gp = WALL_THICKNESS, GLASS_PADDING
        half_w = w / 2
        L, R, B = xc - half_w, xc + half_w, yt + h
        GL, GR, GT, GB2 = L + gp, R - gp, yt + gp, B - gp
        sc, ox = self.scale, self.offset_x
        
        # Left wall
        self.canvas.create_rectangle(ox + (L - wt) * sc, yt * sc, ox + L * sc, B * sc,
                                     fill=COLORS["dispenser_wall"], outline=COLORS["border"], width=max(1, int(sc)))
        # Right wall
        self.canvas.create_rectangle(ox + R * sc, yt * sc, ox + (R + wt) * sc, B * sc,
                                     fill=COLORS["dispenser_wall"], outline=COLORS["border"], width=max(1, int(sc)))
        # Glass interior
        self.canvas.create_rectangle(ox + GL * sc, GT * sc, ox + GR * sc, GB2 * sc,
                                     fill=COLORS["background"], outline="")
        # Floor
        self.canvas.create_rectangle(ox + (L - wt) * sc, GB2 * sc, ox + (R + wt) * sc, B * sc,
                                     fill=COLORS["dispenser_wall"], outline=COLORS["border"], width=max(1, int(sc)))
        # Outlet foot
        ow, oh = OUTLET_WIDTH, OUTLET_HEIGHT
        pts = [xc - ow // 2, B, xc - ow // 2 - 8, B + oh, xc + ow // 2 + 8, B + oh, xc + ow // 2, B]
        flat = []
        for i in range(0, len(pts), 2):
            flat.extend([ox + pts[i] * sc, pts[i + 1] * sc])
        self.canvas.create_polygon(flat, fill=COLORS["dispenser_wall"], outline=COLORS["border"], width=max(1, int(sc)))
        # Outlet opening
        self.canvas.create_rectangle(ox + (xc - ow // 2) * sc, B * sc,
                                     ox + (xc + ow // 2) * sc, (B + 3) * sc,
                                     fill="#2C2C2C", outline=COLORS["border"], width=max(1, int(sc)))
    
    def draw_candies(self) -> None:
        self.clear_candy_items()
        if not self.candies or not self.spring:
            return
        sc, ox = self.scale, self.offset_x
        cx = ox + DISPENSER_CENTER_X * sc
        border_width = max(1, int(CANDY_BORDER_WIDTH * sc))
        for i, candy in enumerate(self.candies):
            self.candy_items.append(candy.draw(self.canvas, cx, self.spring.candy_center_y(i) * sc, CANDY_BORDER_COLOR, border_width))
    
    def redraw(self) -> None:
        self._update_scale()
        self.draw_background()
        if self.spring:
            self.spring.draw_spring(self.scale, self.offset_x)
            self.spring.draw_platform(self.scale, self.offset_x)
            self.draw_candies()
            self.spring.draw_dispensing_candy(self.scale, self.offset_x)


class ArrayVisualization:
    """Draws array visualization: slots, labels, TOP arrow and text."""
    
    def __init__(self, canvas: tk.Canvas):
        self.canvas = canvas
        self.items: List[int] = []
        self.data: List[Optional[Candy]] = []
        self.top = -1
        self.capacity = MAX_CAPACITY
    
    def set_data(self, data: List[Optional[Candy]], top: int, capacity: int) -> None:
        self.data, self.top, self.capacity = data, top, capacity
    
    def _font_height(self, font_tuple: tuple) -> int:
        try:
            return tkfont.Font(root=self.canvas, font=font_tuple).metrics("linespace")
        except:
            return int(abs(font_tuple[1]) * 1.5)
    
    def needed_height(self, pad: int = 8) -> int:
        lh = self._font_height((FONT, LABEL_FONT_SIZE))
        th = self._font_height((FONT, 8, "bold"))
        return pad + lh + 6 + SLOT_HEIGHT + 3 + TOP_MARKER_SIZE + 3 + th + pad
    
    def draw(self, x: int, y: int, w: int) -> None:
        for item in self.items:
            try:
                self.canvas.delete(item)
            except tk.TclError:
                pass
        self.items = []
        
        sw, sh, sp = SLOT_WIDTH, SLOT_HEIGHT, SLOT_SPACING
        total_w = self.capacity * (sw + sp) - sp
        scl = min(1.0, (w - 30) / max(total_w, 1))
        sw_s, sp_s = sw * scl, sp * scl
        sx = x + (w - total_w * scl) / 2
        
        lh = self._font_height((FONT, LABEL_FONT_SIZE))
        
        # Index labels [0]..[9]
        for i in range(self.capacity):
            cx = sx + i * (sw_s + sp_s) + sw_s / 2
            self.items.append(self.canvas.create_text(cx, y + lh, text=f"[{i}]",
                                                      font=(FONT, LABEL_FONT_SIZE), fill=COLORS["text"], anchor="s"))
        
        # Slots
        for i in range(self.capacity):
            sx_i = sx + i * (sw_s + sp_s)
            cx = sx_i + sw_s / 2
            sy = y + lh + 6
            
            if i <= self.top and i < len(self.data) and self.data[i]:
                candy = self.data[i]
                # Filled slot with candy preview
                self.items.append(self.canvas.create_rectangle(sx_i + 2, sy + 2, sx_i + sw_s - 2, sy + sh - 2,
                                                               fill=candy.color, outline=COLORS["text"], width=1))
                text_color = "white" if candy.color != "#FFFFFF" else "black"
                ti = self.canvas.create_text(cx, sy + sh / 2, text=candy.shape[0].upper(),
                                             font=(FONT, VALUE_FONT_SIZE, "bold"), fill=text_color)
                self.items.append(ti)
                fc = COLORS["array_filled"]
            else:
                fc = COLORS["array_empty"]
            
            # Slot border (highlight TOP)
            border_width = 2 if i == self.top else 1
            self.items.append(self.canvas.create_rectangle(sx_i, sy, sx_i + sw_s, sy + sh,
                                                           fill=fc, outline=COLORS["border"], width=border_width))
            
            if i <= self.top and i < len(self.data) and self.data[i]:
                self.canvas.tag_raise(ti)
        
        # TOP arrow and text
        if self.top >= 0:
            px = sx + self.top * (sw_s + sp_s) + sw_s / 2
            py = y + lh + 6 + sh + 3 + TOP_MARKER_SIZE
            self.items.append(self.canvas.create_polygon(px, py, px - TOP_MARKER_SIZE, py - TOP_MARKER_SIZE, px + TOP_MARKER_SIZE, py - TOP_MARKER_SIZE,
                                                         fill=COLORS["array_top"], outline=COLORS["text"], width=2))
            self.items.append(self.canvas.create_text(px, py + 3, text="TOP", font=(FONT, 8, "bold"),
                                                      fill=COLORS["array_top"], anchor="n"))


# ======================================================================
# 6. THE WINDOW - Buttons, Info Panel, Top Candy Panel, Operation Log, Keys
# ======================================================================

class CandyDispenserUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title(WINDOW_TITLE)
        root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        root.minsize(MIN_WIDTH, MIN_HEIGHT)
        root.configure(bg=COLORS["background"])
        
        # Core logic
        self.stack = ArrayStack(MAX_CAPACITY)
        self._pending = False
        
        # Build UI
        self._build_ui()
        self._bind_keys()
        
        # Drawing components
        self.dispenser_drawer = DispenserDrawer(self.dispenser_canvas, None)
        self.spring = SpringPlatform(self.dispenser_canvas, self.dispenser_drawer.redraw)
        self.dispenser_drawer.spring = self.spring
        self.array_view = ArrayVisualization(self.array_canvas)
        self.array_canvas.configure(height=self.array_view.needed_height())
        
        # Initial state
        self.spring.set_initial_state(0)
        self._update_all()
        self.dispenser_drawer.redraw()
        
        root.bind("<Configure>", self._on_resize)
        root.focus_set()
    
    def _build_ui(self) -> None:
        main_container = tk.Frame(self.root, bg=COLORS["background"])
        main_container.pack(fill=tk.BOTH, expand=True, padx=UI_PADDING, pady=UI_PADDING)
        main_container.columnconfigure(0, weight=4)
        main_container.columnconfigure(1, weight=0)
        main_container.columnconfigure(2, weight=3)
        main_container.rowconfigure(1, weight=1)
        
        # Header (centered)
        header = tk.Frame(main_container, bg=COLORS["background"])
        header.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, UI_SECTION_SPACING))
        header.columnconfigure(0, weight=1)
        tk.Label(header, text="Candy Dispenser", font=(FONT, UI_HEADER_FONT_SIZE, "bold"),
                 fg=COLORS["text"], bg=COLORS["background"]).grid(row=0, column=0, pady=5)
        
        # Left: Dispenser visualization
        viz_frame = tk.Frame(main_container, bg=COLORS["background"])
        viz_frame.grid(row=1, column=0, sticky="nsew", padx=(0, UI_PADDING))
        viz_frame.rowconfigure(0, weight=1)
        viz_frame.columnconfigure(0, weight=1)
        self.dispenser_canvas = tk.Canvas(viz_frame, bg=COLORS["background"],
                                          highlightthickness=1, highlightbackground=COLORS["border"])
        self.dispenser_canvas.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.dispenser_canvas.bind("<Configure>", self._on_canvas_resize)
        
        # Middle: Operations panel
        ops_frame = tk.Frame(main_container, bg=COLORS["background"])
        ops_frame.grid(row=1, column=1, sticky="ns", padx=(0, UI_PADDING))
        ops_frame.columnconfigure(0, weight=1)
        tk.Label(ops_frame, text="Operations", font=(FONT, UI_CONTENT_FONT_SIZE, "bold"),
                 fg=COLORS["text"], bg=COLORS["background"], anchor="w").grid(row=0, column=0, pady=(0, 8), padx=8, sticky="ew")
        
        btn_frame = tk.Frame(ops_frame, bg=COLORS["background"])
        btn_frame.grid(row=1, column=0, sticky="n", padx=8)
        btn_frame.columnconfigure(0, weight=1)
        
        btn_style = {"font": (FONT, UI_BUTTON_FONT_SIZE, "bold"), "width": 14, "height": 2,
                     "bd": 1, "relief": tk.RAISED, "cursor": "hand2"}
        
        self.btns = {
            "Push": tk.Button(btn_frame, text="Push", bg=COLORS["success"], fg="white",
                              activebackground=COLORS["success"], activeforeground="white",
                              command=self._push, **btn_style),
            "Pop": tk.Button(btn_frame, text="Pop", bg=COLORS["error"], fg="white",
                             activebackground=COLORS["error"], activeforeground="white",
                             command=self._pop, **btn_style),
            "Top": tk.Button(btn_frame, text="Top", bg=COLORS["info"], fg="white",
                             activebackground=COLORS["info"], activeforeground="white",
                             command=self._top, **btn_style),
            "Len": tk.Button(btn_frame, text="Len", bg=COLORS["border"], fg=COLORS["text"],
                             activebackground=COLORS["border"], activeforeground=COLORS["text"],
                             command=self._len, **btn_style),
            "Is Empty": tk.Button(btn_frame, text="Is Empty", bg=COLORS["border"], fg=COLORS["text"],
                                  activebackground=COLORS["border"], activeforeground=COLORS["text"],
                                  command=self._empty, **btn_style),
        }
        for i, (name, btn) in enumerate(self.btns.items()):
            btn.grid(row=i, column=0, pady=UI_BUTTON_SPACING, sticky="ew")
        
        # Right: Info panel
        info_frame = tk.Frame(main_container, bg=COLORS["background"], width=UI_INFO_WIDTH)
        info_frame.grid(row=1, column=2, sticky="nsew")
        info_frame.grid_propagate(False)
        info_frame.columnconfigure(0, weight=1)
        info_frame.rowconfigure(2, weight=1)
        
        # Stack Info section
        si_frame = tk.LabelFrame(info_frame, text="Stack Info", font=(FONT, UI_CONTENT_FONT_SIZE, "bold"),
                                 fg=COLORS["text"], bg=COLORS["background"], bd=1, relief=tk.GROOVE)
        si_frame.grid(row=0, column=0, sticky="ew", pady=(0, UI_SECTION_SPACING), padx=4)
        si_frame.columnconfigure(1, weight=1)
        self.info_labels = {}
        for i, (label, key) in enumerate([("Size", "size"), ("Capacity", "cap"), ("Available", "avail"),
                                           ("Top Index", "top"), ("Is Empty", "empty"), ("Is Full", "full")]):
            tk.Label(si_frame, text=f"{label}:", font=(FONT, UI_CONTENT_FONT_SIZE), fg=COLORS["text"],
                     bg=COLORS["background"], anchor="w").grid(row=i, column=0, sticky="w", padx=8, pady=2)
            self.info_labels[key] = tk.Label(si_frame, text="—", font=(FONT, UI_CONTENT_FONT_SIZE, "bold"),
                                              fg=COLORS["text"], bg=COLORS["background"], anchor="w")
            self.info_labels[key].grid(row=i, column=1, sticky="w", padx=8, pady=2)
        
        # Top Candy section
        tc_frame = tk.LabelFrame(info_frame, text="Top Candy", font=(FONT, UI_CONTENT_FONT_SIZE, "bold"),
                                 fg=COLORS["text"], bg=COLORS["background"], bd=1, relief=tk.GROOVE)
        tc_frame.grid(row=1, column=0, sticky="ew", pady=(0, UI_SECTION_SPACING), padx=4)
        tc_frame.columnconfigure(1, weight=1)
        self.top_labels = {}
        for i, (label, key) in enumerate([("Color", "color"), ("Shape", "shape"),
                                           ("Index", "idx"), ("Position", "pos")]):
            tk.Label(tc_frame, text=f"{label}:", font=(FONT, UI_CONTENT_FONT_SIZE), fg=COLORS["text"],
                     bg=COLORS["background"], anchor="w").grid(row=i, column=0, sticky="w", padx=8, pady=2)
            self.top_labels[key] = tk.Label(tc_frame, text="—", font=(FONT, UI_CONTENT_FONT_SIZE, "bold"),
                                             fg=COLORS["text"], bg=COLORS["background"], anchor="w")
            self.top_labels[key].grid(row=i, column=1, sticky="w", padx=8, pady=2)
        
        # Operation Log section
        log_frame = tk.LabelFrame(info_frame, text="Operation Log", font=(FONT, UI_CONTENT_FONT_SIZE, "bold"),
                                  fg=COLORS["text"], bg=COLORS["background"], bd=1, relief=tk.GROOVE)
        log_frame.grid(row=2, column=0, sticky="nsew", padx=4)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        self.log_text = tk.Text(log_frame, bg=COLORS["log_bg"], fg=COLORS["text"],
                                font=(FONT, UI_LOG_FONT_SIZE), wrap=tk.WORD, state=tk.DISABLED,
                                highlightthickness=1, highlightbackground=COLORS["border"],
                                padx=6, pady=6, height=5)
        self.log_text.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)
        scrollbar = tk.Scrollbar(log_frame, orient="vertical", command=self.log_text.yview)
        scrollbar.grid(row=0, column=1, sticky="ns", pady=4)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        for tag, color in [("success", COLORS["success"]), ("error", COLORS["error"]),
                           ("info", COLORS["info"]), ("ts", COLORS["border"])]:
            self.log_text.tag_configure(tag, foreground=color)
        
        # Bottom: Array Visualization
        arr_frame = tk.LabelFrame(main_container, text="Array Visualization",
                                  font=(FONT, UI_CONTENT_FONT_SIZE, "bold"), fg=COLORS["text"],
                                  bg=COLORS["background"], bd=1, relief=tk.GROOVE)
        arr_frame.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(UI_SECTION_SPACING, 0))
        arr_frame.columnconfigure(0, weight=1)
        self.array_canvas = tk.Canvas(arr_frame, height=120, bg=COLORS["log_bg"],
                                      highlightthickness=1, highlightbackground=COLORS["border"])
        self.array_canvas.grid(row=0, column=0, sticky="ew", padx=8, pady=8)
        self.array_canvas.bind("<Configure>", self._draw_array)
    
    def _bind_keys(self) -> None:
        key_map = {
            "<Control-p>": self._push, "<Control-P>": self._push,
            "<Control-o>": self._pop, "<Control-O>": self._pop,
            "<Control-t>": self._top, "<Control-T>": self._top,
            "<Control-l>": self._len, "<Control-L>": self._len,
            "<Control-e>": self._empty, "<Control-E>": self._empty,
        }
        for key, handler in key_map.items():
            self.root.bind(key, lambda e, f=handler: f())
    
    def _set_buttons(self, state: str) -> None:
        for btn in self.btns.values():
            btn.configure(state=state)
    
    def _log(self, op: str, msg: str, level: str = "normal") -> None:
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"[{ts}] ", "ts")
        self.log_text.insert(tk.END, f"{op}: ", "info")
        self.log_text.insert(tk.END, f"{msg}\n", level)
        line_count = int(self.log_text.index("end-1c").split(".")[0])
        if line_count > UI_LOG_MAX:
            self.log_text.delete("1.0", f"{line_count - UI_LOG_MAX}.0")
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)
    
    def _update_all(self) -> None:
        self._update_info()
        self._update_top_candy()
        self._update_array()
        self.dispenser_drawer.redraw()
    
    def _update_info(self) -> None:
        s = self.stack
        self.info_labels["size"].configure(text=str(len(s)))
        self.info_labels["cap"].configure(text=str(s.capacity))
        self.info_labels["avail"].configure(text=str(s.available_slots()))
        self.info_labels["top"].configure(text=str(s.top_index))
        self.info_labels["empty"].configure(text="Yes" if s.is_empty() else "No")
        self.info_labels["full"].configure(text="Yes" if s.is_full() else "No")
    
    def _update_top_candy(self) -> None:
        if self.stack.is_empty():
            for v in self.top_labels.values():
                v.configure(text="—")
            return
        c = self.stack.top()
        self.top_labels["color"].configure(text=f"{COLOR_NAMES.get(c.color.upper(), 'Custom')} ({c.color})")
        self.top_labels["shape"].configure(text=c.shape.capitalize())
        self.top_labels["idx"].configure(text=str(self.stack.top_index))
        self.top_labels["pos"].configure(text=f"{len(self.stack)} (from bottom)")
    
    def _update_array(self) -> None:
        self.array_view.set_data(self.stack.get_array_snapshot(), self.stack.top_index, self.stack.capacity)
        self._draw_array()
    
    def _draw_array(self, event=None) -> None:
        if self.array_canvas.winfo_width() > 1:
            self.array_view.draw(10, 8, self.array_canvas.winfo_width() - 20)
    
    def _on_canvas_resize(self, event) -> None:
        self.dispenser_drawer.set_size(event.width, event.height)
        self.dispenser_drawer.redraw()
    
    def _on_resize(self, event) -> None:
        pass
    
    # --- Operation Handlers ---
    
    def _push(self) -> None:
        if self._pending or self.spring.animating:
            return
        if self.stack.is_full():
            self._log("PUSH", "Stack overflow! The dispenser is full.", "error")
            return
        self._pending = True
        self._set_buttons(tk.DISABLED)
        candy = make_random_candy()
        try:
            self.stack.push(candy)
            self._log("PUSH", f"Added {candy.short()}. Size: {len(self.stack)}/{self.stack.capacity}", "success")
        except StackOverflowError as e:
            self._log("PUSH", str(e), "error")
            self._pending = False
            self._set_buttons(tk.NORMAL)
            self._update_all()
            return
        self.dispenser_drawer.set_candies(self.stack.get_stack_contents())
        self.spring.animate_push(len(self.stack),
                                 lambda: (setattr(self, '_pending', False), self._set_buttons(tk.NORMAL), self._update_all()))
    
    def _pop(self) -> None:
        if self._pending or self.spring.animating:
            return
        if self.stack.is_empty():
            self._log("POP", "Stack underflow! The dispenser is empty.", "error")
            return
        self._pending = True
        self._set_buttons(tk.DISABLED)
        candy = self.stack.top()
        try:
            self.stack.pop()
            self._log("POP", f"Dispensed {candy.short()}. Size: {len(self.stack)}/{self.stack.capacity}", "success")
        except StackUnderflowError as e:
            self._log("POP", str(e), "error")
            self._pending = False
            self._set_buttons(tk.NORMAL)
            self._update_all()
            return
        self.dispenser_drawer.set_candies(self.stack.get_stack_contents())
        self.spring.animate_pop(candy, len(self.stack),
                                lambda: (setattr(self, '_pending', False), self._set_buttons(tk.NORMAL), self._update_all()))
    
    def _top(self) -> None:
        if self._pending or self.spring.animating:
            return
        if self.stack.is_empty():
            self._log("TOP", "Cannot access top: Stack is empty.", "error")
            return
        c = self.stack.top()
        self._log("TOP", f"Top: {c.short()}. Index: {self.stack.top_index}", "info")
        self._update_all()
    
    def _len(self) -> None:
        if self._pending or self.spring.animating:
            return
        self._log("LEN", f"Size: {len(self.stack)}. Available: {self.stack.available_slots()}.", "info")
        self._update_all()
    
    def _empty(self) -> None:
        if self._pending or self.spring.animating:
            return
        e = self.stack.is_empty()
        self._log("IS_EMPTY", f"Dispenser is {'empty' if e else 'not empty'}. Size: {len(self.stack)}.",
                  "success" if e else "info")
        self._update_all()


# ======================================================================
# 7. MAIN
# ======================================================================

def main() -> None:
    if "--test" in sys.argv:
        run_tests()
        return
    
    root = tk.Tk()
    try:
        root.iconname("Candy Dispenser")
    except:
        pass
    root.update_idletasks()
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{(sw - WINDOW_WIDTH)//2}+{(sh - WINDOW_HEIGHT)//2}")
    
    app = CandyDispenserUI(root)
    
    def on_close():
        app.spring.stop_animation()
        root.destroy()
        sys.exit(0)
    
    root.protocol("WM_DELETE_WINDOW", on_close)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        on_close()
    except Exception as e:
        print(f"Fatal: {e}")
        sys.exit(1)


# ======================================================================
# TESTS - compact run_tests()
# ======================================================================

def run_tests() -> None:
    print("=" * 50)
    print("CANDY DISPENSER - TEST SUITE")
    print("=" * 50)
    passed = 0
    failed = 0
    
    def ok(name: str) -> None:
        nonlocal passed
        passed += 1
        print(f"  ✓ {name}")
    
    def fl(name: str, err: Exception) -> None:
        nonlocal failed
        failed += 1
        print(f"  ✗ {name}: {err}")
    
    # 1. ArrayStack: push/pop/top/len, LIFO, overflow/underflow errors
    try:
        s = ArrayStack(MAX_CAPACITY)
        assert s.is_empty() and not s.is_full() and len(s) == 0 and s.top_index == -1 and s.available_slots() == MAX_CAPACITY
        assert s.get_array_snapshot() == [None] * MAX_CAPACITY
        for i in range(5):
            s.push(f"item_{i}")
            assert len(s) == i + 1 and s.top_index == i and s.available_slots() == MAX_CAPACITY - i - 1
        assert s.top() == "item_4" and len(s) == 5
        for i in range(4, -1, -1):
            assert s.pop() == f"item_{i}"
            assert len(s) == i and s.top_index == i - 1
        # Errors
        es = ArrayStack(3)
        try: es.pop(); assert False
        except StackUnderflowError: pass
        try: es.top(); assert False
        except StackEmptyError: pass
        fs = ArrayStack(2); fs.push(1); fs.push(2)
        try: fs.push(3); assert False
        except StackOverflowError: pass
        # Array snapshot
        s2 = ArrayStack(5); s2.push("A"); s2.push("B")
        snap = s2.get_array_snapshot()
        assert snap[0] == "A" and snap[1] == "B" and all(v is None for v in snap[2:])
        ok("ArrayStack push/pop/top/len/LIFO/errors/snapshot")
    except Exception as e:
        fl("ArrayStack", e)
    
    # 2. Candy generation and properties
    try:
        fc = CandyFactory(seed=42)
        candies = fc.seq(20)
        assert len(candies) == 20
        assert len({c.shape for c in candies}) >= 2
        assert len({c.color for c in candies}) >= 3
        for c in candies:
            assert c.shape in CANDY_SHAPES
            assert c.color.startswith("#") and len(c.color) == 7
            assert c.size == CANDY_SIZE
            assert "Candy" in c.display()
            assert len(c.short()) > 0
            assert len(c.coords(100, 100)) > 0
        ok("Candy generation and properties")
    except Exception as e:
        fl("Candy", e)
    
    # 3. Animation calculations (spring/platform/candy coordinates)
    try:
        rt = tk.Tk()
        rt.withdraw()
        cv = tk.Canvas(rt, width=600, height=600)
        sp = SpringPlatform(cv, lambda: None)
        prev = sp.spring_height_for_stack(0)
        assert prev == SPRING_MAX_HEIGHT
        for sz in range(1, 11):
            h = sp.spring_height_for_stack(sz)
            assert h < prev
            prev = h
        assert sp.spring_height_for_stack(0) == SPRING_MAX_HEIGHT
        assert sp.spring_height_for_stack(100) == SPRING_MIN_HEIGHT
        assert sp.platform_top_y(SPRING_MIN_HEIGHT) > sp.platform_top_y(SPRING_MAX_HEIGHT)
        assert sp.candy_center_y(0, SPRING_MIN_HEIGHT) > sp.candy_center_y(0, SPRING_MAX_HEIGHT)
        sp.set_initial_state(5)
        assert sp._spring_current_height == sp.spring_height_for_stack(5)
        rt.destroy()
        ok("Anim spring/platform/candy calculations")
    except Exception as e:
        fl("Anim calculations", e)
    
    # 4. Dispenser drawing + candy stacking (candies touch platform and each other)
    try:
        rt = tk.Tk()
        rt.withdraw()
        cv2 = tk.Canvas(rt, width=600, height=600)
        sp2 = SpringPlatform(cv2, lambda: None)
        dd = DispenserDrawer(cv2, sp2)
        c5 = CandyFactory(seed=123).seq(5)
        sp2.set_initial_state(len(c5))
        dd.set_candies(c5)
        dd.redraw()
        # Check items were created
        assert len(cv2.find_all()) > 0
        ys = [sp2.candy_center_y(i) for i in range(5)]
        rad = CANDY_SIZE / 2
        for i in range(4):
            # Bottom of candy i should touch top of candy i+1 (within 1px)
            assert abs((ys[i] - rad) - (ys[i + 1] + rad)) < 1.0
        rt.destroy()
        ok("Dispenser drawing and candy stacking")
    except Exception as e:
        fl("Dispenser drawing", e)
    
    # 5. Integration: stack + candy + drawing
    try:
        s3 = ArrayStack(MAX_CAPACITY)
        fc3 = CandyFactory(seed=999)
        for i in range(7):
            s3.push(fc3.random())
            assert len(s3) == i + 1
        snap3 = s3.get_array_snapshot()
        assert sum(1 for x in snap3 if x is not None) == 7
        assert s3.top() == s3.get_array_snapshot()[s3.top_index]
        for i in range(3):
            popped = s3.pop()
            expected = snap3[s3.top_index + 1]  # top_index + 1 is the index we just popped
            assert popped.shape == expected.shape and popped.color == expected.color
        assert len(s3) == 4 and s3.top_index == 3
        ok("Integration stack + candy + drawing")
    except Exception as e:
        fl("Integration", e)
    
    # 6. Spring-platform alignment (hidden Tk window)
    try:
        rt = tk.Tk()
        rt.withdraw()
        cv3 = tk.Canvas(rt, width=600, height=600)
        sp3 = SpringPlatform(cv3, lambda: None)
        for sz in range(11):
            sp3.set_initial_state(sz)
            assert abs(sp3.platform_top_y() - (GLASS_BOTTOM - sp3._spring_current_height)) < 0.01
        rt.destroy()
        ok("Spring-platform alignment (hidden Tk)")
    except Exception as e:
        fl("Alignment", e)
    
    # 7. Resize handling
    try:
        rt = tk.Tk()
        rt.withdraw()
        cv4 = tk.Canvas(rt, width=600, height=600)
        sp4 = SpringPlatform(cv4, lambda: None)
        dd4 = DispenserDrawer(cv4, sp4)
        fc4 = CandyFactory(seed=42)
        for i in range(5):
            dd4.set_candies([fc4.random() for _ in range(i + 1)])
            sp4.set_initial_state(i + 1)
            dd4.set_size(1200, 800)
            dd4.redraw()
            assert dd4.scale > 0 and DESIGN_WIDTH * dd4.scale <= 1200 + 1 and DESIGN_HEIGHT * dd4.scale <= 800 + 1
        dd4.set_size(1000, 700)
        dd4.redraw()
        assert DESIGN_WIDTH * dd4.scale <= 1000 + 1 and DESIGN_HEIGHT * dd4.scale <= 700 + 1
        rt.destroy()
        ok("Resize handling")
    except Exception as e:
        fl("Resize", e)
    
    # 8. Zero callback exceptions during random operations
    try:
        rt = tk.Tk()
        rt.withdraw()
        cv5 = tk.Canvas(rt, width=600, height=600)
        sp5 = SpringPlatform(cv5, lambda: None)
        dd5 = DispenserDrawer(cv5, sp5)
        s5 = ArrayStack(MAX_CAPACITY)
        fc5 = CandyFactory(seed=42)
        exc = 0
        for _ in range(20):
            if random.random() < 0.5 and not s5.is_full():
                s5.push(fc5.random())
            elif not s5.is_empty():
                s5.pop()
            sp5.set_initial_state(len(s5))
            dd5.set_candies([s5.get_array_snapshot()[i] for i in range(len(s5))])
            try:
                dd5.redraw()
            except Exception:
                exc += 1
        assert exc == 0
        rt.destroy()
        ok("Zero callback exceptions")
    except Exception as e:
        fl("Zero exceptions", e)
    
    # 9. Full roundtrip: fill to capacity (overflow), drain to empty (underflow)
    try:
        rt = tk.Tk()
        rt.withdraw()
        cv6 = tk.Canvas(rt, width=600, height=600)
        sp6 = SpringPlatform(cv6, lambda: None)
        dd6 = DispenserDrawer(cv6, sp6)
        s6 = ArrayStack(MAX_CAPACITY)
        fc6 = CandyFactory(seed=42)
        for i in range(10):
            s6.push(fc6.random())
            sp6.set_initial_state(len(s6))
            dd6.set_candies([s6.get_array_snapshot()[i] for i in range(len(s6))])
            dd6.redraw()
        assert len(s6) == 10 and s6.is_full()
        try: s6.push(fc6.random()); assert False
        except StackOverflowError: pass
        while not s6.is_empty():
            s6.pop()
            sp6.set_initial_state(len(s6))
            dd6.set_candies([s6.get_array_snapshot()[i] for i in range(len(s6))])
            dd6.redraw()
        assert len(s6) == 0 and s6.is_empty()
        assert abs(sp6._spring_current_height - SPRING_MAX_HEIGHT) < 0.1
        assert abs(sp6.platform_top_y() - (GLASS_BOTTOM - SPRING_MAX_HEIGHT)) < 0.1
        try: s6.pop(); assert False
        except StackUnderflowError: pass
        rt.destroy()
        ok("Fill/overflow/drain/underflow roundtrip")
    except Exception as e:
        fl("Roundtrip", e)
    
    print("=" * 50)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 50)
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()