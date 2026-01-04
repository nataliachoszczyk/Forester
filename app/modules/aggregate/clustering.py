"""Clustering and graph-based mask merging utilities."""

from typing import List, Dict, Set, Optional
import numpy as np
from app.modules.aggregate.tile import TileMask, MergedCluster
import csv

def build_mask_graph(
    global_masks: List[TileMask],
    iou_thr: float = 0.5,
    tile_size: int = 1024,
    overlap: float = 0.1
) -> Dict[int, Set[int]]:
    """Build adjacency graph of overlapping masks using IoU."""
    
    overlap_px = int(tile_size * overlap)
    step = tile_size - overlap_px

    grid = {}
    for idx, tm in enumerate(global_masks):
        col = tm.x0 // step
        row = tm.y0 // step
        grid.setdefault((row, col), []).append(idx)

    neihgbours = [
        (0, 0),
        (0, 1),
        (0, -1),
        (1, 0),
        (-1, 0),
        (1, 1),
        (1, -1),
        (-1, 1),
        (-1, -1)
    ]

    graph = {i: set() for i in range(len(global_masks))}
    
    bboxes = [gm.bbox for gm in global_masks]

    def bboxes_overlap(b1, b2):
        return not (b1[2] < b2[0] or b2[2] < b1[0] or b1[3] < b2[1] or b2[3] < b1[1])

    for (row, col), mask_list in grid.items():
        cand = []
        for dr, dc in neihgbours:
            key = (row + dr, col + dc)
            if key in grid:
                cand.extend(grid[key])

        for i in mask_list:
            b_i = bboxes[i]

            for j in cand:
                if j <= i: continue
                b_j = bboxes[j]
                
                if not bboxes_overlap(b_i, b_j):
                    continue

                m_i = global_masks[i]
                m_j = global_masks[j]
                
                sl = m_i.intersect(m_j)
                if sl is None: continue

                iou = m_i.iou(m_j, sl)
                if iou > iou_thr:
                    graph[i].add(j)
                    graph[j].add(i)

    return graph

def find_connected_components(graph: Dict[int, Set[int]]) -> List[List[int]]:
    """Find connected components in a graph."""
    visited = set()
    comps = []
    for node in graph.keys():
        if node not in visited:
            stack = [node]
            comp = []
            while stack:
                n = stack.pop()
                if n not in visited:
                    visited.add(n)
                    comp.append(n)
                    stack.extend(graph.get(n, []))
            comps.append(comp)
    return comps


def merge_cluster(global_masks: List[TileMask], cluster: List[int]) -> Optional[MergedCluster]:
    """Merge a cluster of tile masks into one global mask."""
    min_x, min_y = float('inf'), float('inf')
    max_x, max_y = float('-inf'), float('-inf')
    
    for idx in cluster:
        bbox = global_masks[idx].bbox

        min_x = min(min_x, bbox[0])
        min_y = min(min_y, bbox[1])
        max_x = max(max_x, bbox[2])
        max_y = max(max_y, bbox[3])


    cluster_w = int(max_x - min_x + 1)
    cluster_h = int(max_y - min_y + 1)
    
    merged_crop = np.zeros((cluster_h, cluster_w), dtype=np.uint8)

    for idx in cluster:
        tm = global_masks[idx]
        m = tm.mask.astype(np.uint8)
        h_tile, w_tile = m.shape

        mask_x_start = tm.x0
        mask_y_start = tm.y0

        mask_x_end = mask_x_start + w_tile
        mask_y_end = mask_y_start + h_tile

        inter_x1 = max(min_x, mask_x_start)
        inter_y1 = max(min_y, mask_y_start)
        inter_x2 = min(max_x + 1, mask_x_end) 
        inter_y2 = min(max_y + 1, mask_y_end)

        if inter_x2 <= inter_x1 or inter_y2 <= inter_y1:
            continue

        dst_x1 = int(inter_x1 - min_x)
        dst_y1 = int(inter_y1 - min_y)
        dst_x2 = int(inter_x2 - min_x)
        dst_y2 = int(inter_y2 - min_y)

        src_x1 = int(inter_x1 - mask_x_start)
        src_y1 = int(inter_y1 - mask_y_start)
        src_x2 = int(inter_x2 - mask_x_start)
        src_y2 = int(inter_y2 - mask_y_start)

        merged_crop[dst_y1:dst_y2, dst_x1:dst_x2] = np.maximum(
            merged_crop[dst_y1:dst_y2, dst_x1:dst_x2],
            m[src_y1:src_y2, src_x1:src_x2]
        )
        
    return MergedCluster(merged_crop, int(min_x), int(min_y))

def load_metadata_csv(path: str) -> List[dict]:
    """Load tiles metadata from CSV."""
    out = []
    with open(path, "r", newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            out.append({
                "filename": row["filename"],
                "x_start": int(row["x_start"]),
                "y_start": int(row["y_start"]),
                "x_stop": int(row.get("x_stop", row.get("x_start"))),
                "y_stop": int(row.get("y_stop", row.get("y_start")))
            })
    return out

def build_global_masks(predictions: List[dict], metadata: List[dict]) -> List[TileMask]:
    """Convert predictions and metadata into global tile masks."""
    tile_map = {m["filename"]: m for m in metadata}
    global_masks = []
    

    for pred in predictions:
        fname = pred.get("file_name")
        info = tile_map[fname]
        x0, y0 = info["x_start"], info["y_start"]
        valid_w = info["x_stop"] - x0
        valid_h = info["y_stop"] - y0

        mask_paths = pred.get("masks", [])
        local_boxes = pred.get("boxes", []) 

        for mask_path, box in zip(mask_paths, local_boxes):
            lx1, ly1, lx2, ly2 = map(int, box)
            gx1 = x0 + lx1
            gy1 = y0 + ly1
            gx2 = x0 + lx2
            gy2 = y0 + ly2
            
            gbbox = (gx1, gy1, gx2, gy2)
            
            global_masks.append(TileMask(
                mask_path, 
                x0, 
                y0, 
                valid_h, 
                valid_w, 
                bbox=gbbox  
            ))


    return global_masks