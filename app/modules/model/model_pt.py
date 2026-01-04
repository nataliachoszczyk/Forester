"""PyTorch model predictor for segmentation inference."""

import os
import glob
import json
import numpy as np
import torch
import rasterio
import warnings
import torch
import torchvision
from torchvision import ops

class Predictor:
    def __init__(self, model_path, num_classes=1, confidence_threshold=0.5, bands=(1,2,3), output_dir="./prediction_results"):
        self.model_path = model_path
        self.num_classes = num_classes
        self.confidence_threshold = confidence_threshold
        self.bands = bands
        self.output_dir = output_dir
        
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None

        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "masks"), exist_ok=True)

    def load_model(self):
        print(f"Loading TorchScript model from {self.model_path}...")
        print(f"Using device: {self.device}")
        
        try:
            self.model = torch.jit.load(self.model_path, map_location=self.device)
            self.model.eval()
        except Exception as e:
            print(f"FATAL ERROR: Could not load model.  {e}")
            raise e

    @staticmethod
    def _load_tiff_as_rgb(path, bands):
        with rasterio.open(path) as src:
            img = np.stack([src.read(b) for b in bands], axis=-1)


        return img

    def predict(self, images_path):

        if self.model is None:
            self.load_model()

        files = glob.glob(os.path.join(images_path, "*.tif")) + \
                    glob.glob(os.path.join(images_path, "*.tiff"))
        files.sort()

        results = []

        print(f"Running predictions on {len(files)} files...")

        for file_path in files:
            try:
                file_name = os.path.basename(file_path)
                
                image_rgb = self._load_tiff_as_rgb(file_path, self.bands)
                input_tensor = torch.as_tensor(image_rgb.astype("float32").transpose(2, 0, 1))
                input_tensor = input_tensor.to(self.device)

                with torch.no_grad():
                    outputs = self.model(input_tensor)
                    
                    pred_boxes = outputs[0]
                    pred_classes = outputs[1]
                    pred_masks = outputs[2]
                    pred_scores = outputs[3]

                mask_paths = []
                

                valid_indices = [i for i, score in enumerate(pred_scores) if score >= self.confidence_threshold]
                
                final_boxes = []
                final_scores = []
                final_classes = []

                for i in valid_indices:

                    mask_raw = pred_masks[i].cpu().squeeze().numpy()
                    mask_binary = (mask_raw > 0.5).astype(np.uint8)
                    
                    mask_file = os.path.join(self.output_dir, "masks", f"{file_name}_mask_{i}.npy")
                    np.save(mask_file, mask_binary)
                    mask_paths.append(mask_file)
                    
                    final_boxes.append(pred_boxes[i].cpu().numpy().tolist())
                    final_scores.append(float(pred_scores[i].cpu().item()))
                    final_classes.append(int(pred_classes[i].cpu().item()))

                prediction_data = {
                    "file_name": file_name,
                    "file_path": file_path,
                    "height": image_rgb.shape[0],
                    "width": image_rgb.shape[1],
                    "num_instances": len(valid_indices),
                    "boxes": final_boxes,
                    "masks": mask_paths,
                    "scores": final_scores,
                    "classes": final_classes
                }
                
                results.append(prediction_data)
                print(f"Processed {file_name}: Found {len(valid_indices)} objects.")

            except Exception as e:
                print(f"Error processing {file_path}: {e}")
                import traceback
                traceback.print_exc()

        self.save_predictions_json(results)

    def save_predictions_json(self, results, filename="predictions.json"):
        out_path = os.path.join(self.output_dir, filename)
        with open(out_path, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to {out_path}")