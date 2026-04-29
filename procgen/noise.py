import math
import random
from typing import Optional, List, Tuple


class PerlinNoise2D:
    def __init__(self, seed: Optional[int] = None):
        self.seed = seed if seed is not None else random.randint(0, 1000000)
        self._random = random.Random(self.seed)
        
        self.permutation = [i for i in range(256)]
        self._random.shuffle(self.permutation)
        self.permutation += self.permutation
        
        self._gradients = [
            (1, 1), (-1, 1), (1, -1), (-1, -1),
            (1, 0), (-1, 0), (0, 1), (0, -1)
        ]
        
    def _get_gradient(self, x: int, y: int) -> Tuple[float, float]:
        idx = self.permutation[(x & 255) + self.permutation[y & 255]] % len(self._gradients)
        return self._gradients[idx]
    
    def _fade(self, t: float) -> float:
        return t * t * t * (t * (t * 6 - 15) + 10)
    
    def _lerp(self, a: float, b: float, t: float) -> float:
        return a + t * (b - a)
    
    def _dot(self, grad: Tuple[float, float], x: float, y: float) -> float:
        return grad[0] * x + grad[1] * y
    
    def noise(self, x: float, y: float) -> float:
        X = int(math.floor(x)) & 255
        Y = int(math.floor(y)) & 255
        
        x -= math.floor(x)
        y -= math.floor(y)
        
        u = self._fade(x)
        v = self._fade(y)
        
        grad00 = self._get_gradient(X, Y)
        grad01 = self._get_gradient(X, Y + 1)
        grad10 = self._get_gradient(X + 1, Y)
        grad11 = self._get_gradient(X + 1, Y + 1)
        
        dot00 = self._dot(grad00, x, y)
        dot01 = self._dot(grad01, x, y - 1)
        dot10 = self._dot(grad10, x - 1, y)
        dot11 = self._dot(grad11, x - 1, y - 1)
        
        x1 = self._lerp(dot00, dot10, u)
        x2 = self._lerp(dot01, dot11, u)
        y1 = self._lerp(x1, x2, v)
        
        return y1
    
    def octave_noise(self, x: float, y: float, octaves: int = 4, 
                     persistence: float = 0.5, lacunarity: float = 2.0) -> float:
        total = 0.0
        frequency = 1.0
        amplitude = 1.0
        max_value = 0.0
        
        for _ in range(octaves):
            total += self.noise(x * frequency, y * frequency) * amplitude
            max_value += amplitude
            amplitude *= persistence
            frequency *= lacunarity
            
        return total / max_value
    
    def normalized_noise(self, x: float, y: float, octaves: int = 4) -> float:
        value = self.octave_noise(x, y, octaves)
        return (value + 1) / 2


class SimplexNoise2D:
    def __init__(self, seed: Optional[int] = None):
        self.seed = seed if seed is not None else random.randint(0, 1000000)
        self._random = random.Random(self.seed)
        
        self.permutation = [i for i in range(256)]
        self._random.shuffle(self.permutation)
        self.permutation += self.permutation
        
        self.F2 = 0.5 * (math.sqrt(3) - 1)
        self.G2 = (3 - math.sqrt(3)) / 6
        
        self._gradients = [
            (1, 1), (-1, 1), (1, -1), (-1, -1),
            (1, 0), (-1, 0), (0, 1), (0, -1)
        ]
        
    def _get_gradient(self, idx: int) -> Tuple[float, float]:
        return self._gradients[idx % len(self._gradients)]
    
    def _dot(self, g: Tuple[float, float], x: float, y: float) -> float:
        return g[0] * x + g[1] * y
    
    def noise(self, x: float, y: float) -> float:
        s = (x + y) * self.F2
        i = int(math.floor(x + s))
        j = int(math.floor(y + s))
        
        t = (i + j) * self.G2
        X0 = i - t
        Y0 = j - t
        x0 = x - X0
        y0 = y - Y0
        
        if x0 > y0:
            i1, j1 = 1, 0
        else:
            i1, j1 = 0, 1
            
        x1 = x0 - i1 + self.G2
        y1 = y0 - j1 + self.G2
        x2 = x0 - 1.0 + 2.0 * self.G2
        y2 = y0 - 1.0 + 2.0 * self.G2
        
        ii = i & 255
        jj = j & 255
        
        gi0 = self.permutation[ii + self.permutation[jj]]
        gi1 = self.permutation[ii + i1 + self.permutation[jj + j1]]
        gi2 = self.permutation[ii + 1 + self.permutation[jj + 1]]
        
        n0 = 0.0
        t0 = 0.5 - x0*x0 - y0*y0
        if t0 >= 0:
            t0 *= t0
            n0 = t0 * t0 * self._dot(self._get_gradient(gi0), x0, y0)
            
        n1 = 0.0
        t1 = 0.5 - x1*x1 - y1*y1
        if t1 >= 0:
            t1 *= t1
            n1 = t1 * t1 * self._dot(self._get_gradient(gi1), x1, y1)
            
        n2 = 0.0
        t2 = 0.5 - x2*x2 - y2*y2
        if t2 >= 0:
            t2 *= t2
            n2 = t2 * t2 * self._dot(self._get_gradient(gi2), x2, y2)
            
        return 70.0 * (n0 + n1 + n2)
    
    def octave_noise(self, x: float, y: float, octaves: int = 4,
                     persistence: float = 0.5, lacunarity: float = 2.0) -> float:
        total = 0.0
        frequency = 1.0
        amplitude = 1.0
        max_value = 0.0
        
        for _ in range(octaves):
            total += self.noise(x * frequency, y * frequency) * amplitude
            max_value += amplitude
            amplitude *= persistence
            frequency *= lacunarity
            
        return total / max_value if max_value > 0 else 0.0
    
    def normalized_noise(self, x: float, y: float, octaves: int = 4) -> float:
        value = self.octave_noise(x, y, octaves)
        return (value + 1) / 2


class NoiseMapGenerator:
    def __init__(self, seed: Optional[int] = None, use_simplex: bool = True):
        self.seed = seed if seed is not None else random.randint(0, 1000000)
        
        if use_simplex:
            self._noise = SimplexNoise2D(self.seed)
        else:
            self._noise = PerlinNoise2D(self.seed)
            
    def generate_1d_heightmap(self, width: int, scale: float = 0.05,
                               octaves: int = 4, base_height: int = 0) -> List[int]:
        heights = []
        for x in range(width):
            noise_val = self._noise.normalized_noise(x * scale, 0, octaves)
            heights.append(int(base_height + noise_val * 100))
        return heights
    
    def generate_2d_map(self, width: int, height: int, 
                        scale: float = 0.05, octaves: int = 4) -> List[List[float]]:
        map_data = []
        for y in range(height):
            row = []
            for x in range(width):
                noise_val = self._noise.normalized_noise(x * scale, y * scale, octaves)
                row.append(noise_val)
            map_data.append(row)
        return map_data
    
    def generate_region_map(self, width: int, height: int,
                            regions: List[dict], scale: float = 0.03,
                            octaves: int = 3) -> List[List[dict]]:
        noise_map = self.generate_2d_map(width, height, scale, octaves)
        
        region_map = []
        for y in range(height):
            row = []
            for x in range(width):
                value = noise_map[y][x]
                for region in sorted(regions, key=lambda r: r['threshold']):
                    if value <= region['threshold']:
                        row.append(region)
                        break
                else:
                    row.append(regions[-1] if regions else None)
            region_map.append(row)
        return region_map
    
    def get_spawn_points(self, width: int, height: int,
                         count: int, scale: float = 0.02,
                         threshold_min: float = 0.3,
                         threshold_max: float = 0.7) -> List[Tuple[int, int]]:
        spawn_points = []
        attempts = 0
        max_attempts = count * 10
        
        while len(spawn_points) < count and attempts < max_attempts:
            x = random.randint(0, width - 1)
            y = random.randint(0, height - 1)
            
            noise_val = self._noise.normalized_noise(x * scale, y * scale)
            
            if threshold_min <= noise_val <= threshold_max:
                spawn_points.append((x, y))
                
            attempts += 1
            
        return spawn_points
    
    def reshape(self, new_seed: Optional[int] = None, use_simplex: bool = True):
        if new_seed is not None:
            self.seed = new_seed
        else:
            self.seed = random.randint(0, 1000000)
            
        if use_simplex:
            self._noise = SimplexNoise2D(self.seed)
        else:
            self._noise = PerlinNoise2D(self.seed)


class CellularAutomata:
    def __init__(self, seed: Optional[int] = None):
        self.seed = seed if seed is not None else random.randint(0, 1000000)
        self._random = random.Random(self.seed)
        
    def generate_initial(self, width: int, height: int, 
                         fill_probability: float = 0.45) -> List[List[bool]]:
        grid = []
        for y in range(height):
            row = []
            for x in range(width):
                row.append(self._random.random() < fill_probability)
            grid.append(row)
        return grid
    
    def smooth(self, grid: List[List[bool]], iterations: int = 5,
               birth_limit: int = 4, death_limit: int = 4) -> List[List[bool]]:
        height = len(grid)
        width = len(grid[0]) if height > 0 else 0
        
        for _ in range(iterations):
            new_grid = []
            for y in range(height):
                new_row = []
                for x in range(width):
                    neighbors = self._count_neighbors(grid, x, y)
                    
                    if grid[y][x]:
                        if neighbors < death_limit:
                            new_row.append(False)
                        else:
                            new_row.append(True)
                    else:
                        if neighbors > birth_limit:
                            new_row.append(True)
                        else:
                            new_row.append(False)
                new_grid.append(new_row)
            grid = new_grid
            
        return grid
    
    def _count_neighbors(self, grid: List[List[bool]], x: int, y: int) -> int:
        count = 0
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                    
                nx = x + dx
                ny = y + dy
                
                if 0 <= ny < len(grid) and 0 <= nx < len(grid[0]):
                    if grid[ny][nx]:
                        count += 1
                else:
                    count += 1
                    
        return count
    
    def generate_cave(self, width: int, height: int,
                      fill_probability: float = 0.45,
                      iterations: int = 5) -> List[List[bool]]:
        grid = self.generate_initial(width, height, fill_probability)
        grid = self.smooth(grid, iterations)
        return grid


_noise_generators: dict = {}


def get_noise_generator(seed: Optional[int] = None, key: str = "default") -> NoiseMapGenerator:
    global _noise_generators
    
    if key not in _noise_generators:
        _noise_generators[key] = NoiseMapGenerator(seed)
        
    return _noise_generators[key]


def clear_noise_generators():
    global _noise_generators
    _noise_generators.clear()
