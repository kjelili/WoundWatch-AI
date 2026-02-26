"""
Wound analysis inference engine
Provides computer vision analysis of wound images
"""
import numpy as np
from PIL import Image
import cv2
from skimage import color, filters, measure, morphology
from typing import Dict, Any, Optional
import boto3
from io import BytesIO
from config import settings


class WoundAnalyzer:
    """AI-powered wound analysis engine"""
    
    def __init__(self):
        self.model_loaded = True  # In production, load actual model
        self.model_version = "1.0"
        self.s3_client = None
        self._init_storage()
    
    def _init_storage(self):
        """Initialize S3 client for image retrieval"""
        try:
            self.s3_client = boto3.client(
                's3',
                endpoint_url=settings.S3_ENDPOINT,
                aws_access_key_id=settings.S3_ACCESS_KEY,
                aws_secret_access_key=settings.S3_SECRET_KEY,
                region_name=settings.S3_REGION,
                use_ssl=settings.S3_USE_SSL
            )
        except Exception as e:
            print(f"Warning: Could not initialize S3 client: {e}")
    
    def _load_image(self, image_uri: str) -> np.ndarray:
        """Load image from URI (S3 or local)"""
        if image_uri.startswith("s3://"):
            # Extract bucket and key
            parts = image_uri.replace("s3://", "").split("/", 1)
            bucket = parts[0]
            key = "/".join(parts[1:])
            
            # Download from S3
            response = self.s3_client.get_object(Bucket=bucket, Key=key)
            image_data = response['Body'].read()
            image = Image.open(BytesIO(image_data))
        else:
            # Local file
            image = Image.open(image_uri)
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        return np.array(image)
    
    def _normalize_color(self, image: np.ndarray) -> np.ndarray:
        """Color normalization to reduce lighting and skin tone bias"""
        # Convert to LAB color space
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        
        # Normalize L channel (lightness)
        l_channel = lab[:, :, 0]
        l_normalized = cv2.normalize(l_channel, None, 0, 255, cv2.NORM_MINMAX)
        lab[:, :, 0] = l_normalized
        
        # Convert back to RGB
        normalized = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        return normalized
    
    def _segment_wound_region(self, image: np.ndarray) -> np.ndarray:
        """Segment wound region from surrounding skin"""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, 11, 2
        )
        
        # Morphological operations to clean up
        kernel = np.ones((5, 5), np.uint8)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        
        return thresh
    
    def _calculate_redness_score(self, image: np.ndarray, mask: np.ndarray) -> float:
        """Calculate redness index within wound region"""
        # Extract red channel
        red_channel = image[:, :, 0].astype(float)
        green_channel = image[:, :, 1].astype(float)
        blue_channel = image[:, :, 2].astype(float)
        
        # Calculate redness index (red / (red + green + blue))
        total_intensity = red_channel + green_channel + blue_channel
        total_intensity = np.where(total_intensity == 0, 1, total_intensity)  # Avoid division by zero
        
        redness_index = red_channel / total_intensity
        
        # Apply mask
        masked_redness = np.where(mask > 0, redness_index, 0)
        
        # Calculate mean redness in wound region
        wound_pixels = np.sum(mask > 0)
        if wound_pixels == 0:
            return 0.0
        
        mean_redness = np.sum(masked_redness) / wound_pixels
        
        # Normalize to 0-1 scale
        return float(np.clip(mean_redness, 0, 1))
    
    def _detect_dehiscence(self, image: np.ndarray, mask: np.ndarray) -> float:
        """Detect wound edge separation (dehiscence)"""
        # Find edges in the wound region
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        # Apply mask
        masked_edges = cv2.bitwise_and(edges, mask)
        
        # Calculate edge density in wound region
        wound_pixels = np.sum(mask > 0)
        if wound_pixels == 0:
            return 0.0
        
        edge_density = np.sum(masked_edges > 0) / wound_pixels
        
        # High edge density may indicate separation
        return float(np.clip(edge_density, 0, 1))
    
    def _detect_necrosis(self, image: np.ndarray, mask: np.ndarray) -> float:
        """Detect tissue necrosis/slough"""
        # Convert to HSV for better color analysis
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        
        # Necrotic tissue often appears darker/black or yellowish
        # Check for low brightness (V channel)
        v_channel = hsv[:, :, 2].astype(float)
        
        # Apply mask
        masked_v = np.where(mask > 0, v_channel, 255)
        
        # Calculate mean brightness in wound region
        wound_pixels = np.sum(mask > 0)
        if wound_pixels == 0:
            return 0.0
        
        mean_brightness = np.sum(masked_v) / wound_pixels
        
        # Lower brightness indicates potential necrosis
        # Normalize: 0 (bright) to 1 (dark/necrotic)
        necrosis_score = 1.0 - (mean_brightness / 255.0)
        
        return float(np.clip(necrosis_score, 0, 1))
    
    def _detect_exudate(self, image: np.ndarray, mask: np.ndarray) -> float:
        """Detect exudate (discharge) presence"""
        # Exudate often appears as shiny/reflective areas
        # Use texture analysis with variance
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Calculate local variance (texture measure)
        kernel = np.ones((5, 5), np.float32) / 25
        local_mean = cv2.filter2D(gray.astype(np.float32), -1, kernel)
        local_variance = cv2.filter2D((gray.astype(np.float32) - local_mean) ** 2, -1, kernel)
        
        # Apply mask
        masked_variance = np.where(mask > 0, local_variance, 0)
        
        # Calculate mean variance in wound region
        wound_pixels = np.sum(mask > 0)
        if wound_pixels == 0:
            return 0.0
        
        mean_variance = np.sum(masked_variance) / wound_pixels
        
        # Normalize to 0-1 (higher variance may indicate exudate)
        exudate_score = min(mean_variance / 1000.0, 1.0)
        
        return float(exudate_score)
    
    def _create_heatmap(self, image: np.ndarray, mask: np.ndarray, 
                       redness_score: float) -> Optional[str]:
        """Create heatmap overlay for explainability"""
        # Create a simple heatmap based on redness
        heatmap = np.zeros_like(image[:, :, 0])
        
        # Apply redness visualization
        red_channel = image[:, :, 0].astype(float)
        heatmap = np.where(mask > 0, red_channel, 0)
        
        # Normalize
        if np.max(heatmap) > 0:
            heatmap = (heatmap / np.max(heatmap) * 255).astype(np.uint8)
        
        # Convert to RGB heatmap
        heatmap_rgb = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
        
        # Blend with original image
        overlay = cv2.addWeighted(image, 0.7, heatmap_rgb, 0.3, 0)
        
        # Save overlay (in production, upload to S3)
        # For now, return None (would need to save and return URI)
        return None
    
    def analyze_wound(self, image_uri: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Main analysis function"""
        try:
            # Load and preprocess image
            image = self._load_image(image_uri)
            normalized_image = self._normalize_color(image)
            
            # Segment wound region
            wound_mask = self._segment_wound_region(normalized_image)
            
            # Calculate feature scores
            redness_score = self._calculate_redness_score(normalized_image, wound_mask)
            dehiscence_score = self._detect_dehiscence(normalized_image, wound_mask)
            necrosis_score = self._detect_necrosis(normalized_image, wound_mask)
            exudate_score = self._detect_exudate(normalized_image, wound_mask)
            
            # Calculate overall confidence (based on mask quality and feature consistency)
            mask_coverage = np.sum(wound_mask > 0) / (wound_mask.shape[0] * wound_mask.shape[1])
            confidence = min(mask_coverage * 0.8 + 0.2, 1.0)  # At least 20% confidence
            
            # Create heatmap overlay
            overlay_uri = self._create_heatmap(normalized_image, wound_mask, redness_score)
            
            return {
                "redness_score": redness_score,
                "dehiscence_score": dehiscence_score,
                "necrosis_score": necrosis_score,
                "exudate_score": exudate_score,
                "confidence": confidence,
                "overlay_uri": overlay_uri,
                "model_version": self.model_version,
                "features": {
                    "mask_coverage": float(mask_coverage),
                    "wound_area_pixels": int(np.sum(wound_mask > 0)),
                    "image_dimensions": list(image.shape[:2])
                }
            }
        except Exception as e:
            raise Exception(f"Analysis error: {str(e)}")
