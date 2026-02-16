import React, { useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from '../components/ui/button';
import { Card, CardHeader, CardTitle, CardContent } from '../components/ui/card';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Label } from '../components/ui/label';
import { Progress } from '../components/ui/progress';
import { Badge } from '../components/ui/badge';
import { ArrowLeft, Upload, Loader2, Check, X, ExternalLink, AlertTriangle } from 'lucide-react';

// REMINDER: DO NOT HARDCODE THE URL - use same origin to avoid cross-domain cookie issues
const API = `${window.location.origin}/api`;

const CONDITIONS = [
  { value: 'NEW', label: 'New', desc: 'The item is brand new, unused, unopened' },
  { value: 'NEW_OPEN_BOX', label: 'New - Open Box', desc: '' },
  { value: 'CERTIFIED_REFURBISHED', label: 'Certified Refurbished', desc: '' },
  { value: 'SELLER_REFURBISHED', label: 'Seller Refurbished', desc: '' },
  { value: 'USED', label: 'Used', desc: '' },
  { value: 'FOR_PARTS', label: 'For Parts or Not Working', desc: '' }
];

export default function CreateListing({ user }) {
  const navigate = useNavigate();
  const [step, setStep] = useState(1); // 1: Upload, 2: Details, 3: Processing, 4: Review, 5: Success
  const [images, setImages] = useState([]);
  const [jobId, setJobId] = useState(null);
  const [condition, setCondition] = useState('NEW');
  const [notes, setNotes] = useState('');
  const [processing, setProcessing] = useState(false);
  const [progress, setProgress] = useState(0);
  const [processingStep, setProcessingStep] = useState('');
  const [analysis, setAnalysis] = useState(null);
  const [useProcessed, setUseProcessed] = useState(false);
  const [removingBg, setRemovingBg] = useState(false);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [price, setPrice] = useState(0);
  const [publishing, setPublishing] = useState(false);
  const [listingUrl, setListingUrl] = useState('');
  const cameraInputRef = useRef(null);

  const normalizeSelectedImages = (files) => {
    if (files.length > 6) {
      alert('Please upload 2-6 images');
      return;
    }
    setImages(files);
  };

  const handleImageUpload = (e) => {
    const files = Array.from(e.target.files || []);
    normalizeSelectedImages(files);
    e.target.value = '';
  };

  const handleCameraCapture = (e) => {
    const captured = Array.from(e.target.files || []);
    if (!captured.length) return;

    const updatedFiles = [...images, ...captured];
    normalizeSelectedImages(updatedFiles);
    e.target.value = '';
  };

  const handleRemoveImage = (index) => {
    setImages(images.filter((_, i) => i !== index));
  };

  const handleUploadSubmit = async () => {
    if (images.length < 2 || images.length > 6) {
      alert('Please upload 2-6 images');
      return;
    }

    try {
      const formData = new FormData();
      images.forEach((img) => formData.append('files', img));

      const response = await axios.post(`${API}/listing/upload`, formData, {
        withCredentials: true,
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      setJobId(response.data.job_id);
      setStep(2);
    } catch (error) {
      console.error('Upload failed:', error);
      alert('Failed to upload images');
    }
  };

  const handleAnalyze = async () => {
    setStep(3);
    setProcessing(true);
    setProgress(0);
    let progressInterval;

    try {
      // Simulate progress
      progressInterval = setInterval(() => {
        setProgress((prev) => {
          if (prev < 90) return prev + 10;
          return prev;
        });
      }, 500);

      setProcessingStep('Analyzing product...');

      const formData = new FormData();
      formData.append('job_id', jobId);
      formData.append('condition', condition);
      if (notes) formData.append('notes', notes);

      const response = await axios.post(`${API}/listing/analyze`, formData, {
        withCredentials: true
      });

      setProgress(100);

      setAnalysis(response.data);
      setTitle(response.data.title);
      setDescription(response.data.description);
      setPrice(response.data.price);
      setStep(4);
    } catch (error) {
      console.error('Analysis failed:', error);
      if (error.response?.status === 403) {
        alert(error.response.data.detail);
      } else {
        alert('Analysis failed. Please try again.');
      }
      setStep(2);
    } finally {
      if (progressInterval) clearInterval(progressInterval);
      setProcessing(false);
    }
  };

  const handlePublish = async () => {
    setPublishing(true);

    try {
      // Update draft first
      const formData = new FormData();
      formData.append('title', title);
      formData.append('description', description);
      formData.append('price', price.toString());
      formData.append('use_processed', useProcessed.toString());

      await axios.put(`${API}/listing/draft/${jobId}`, formData, {
        withCredentials: true
      });

      // Publish to eBay
      const response = await axios.post(`${API}/listing/publish/${jobId}`, {}, {
        withCredentials: true
      });

      setListingUrl(response.data.listing_url);
      setStep(5);
    } catch (error) {
      console.error('Publish failed:', error);
      alert(error.response?.data?.detail || 'Failed to publish listing');
    } finally {
      setPublishing(false);
    }
  };

  return (
    <div className="min-h-screen bg-background pb-20">
      {/* Top Bar */}
      <div className="sticky top-0 z-30 bg-white/80 backdrop-blur border-b border-slate-200/60">
        <div className="container max-w-5xl mx-auto px-4 sm:px-6 py-3 flex items-center justify-between">
          <Button variant="ghost" size="sm" onClick={() => navigate('/dashboard')}>
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back
          </Button>
          <h2 className="text-lg font-semibold">Create Listing</h2>
          <div className="w-20"></div>
        </div>
      </div>

      <div className="container max-w-5xl mx-auto px-4 sm:px-6 py-6 sm:py-8">
        {/* Step Indicator */}
        <div className="mb-8" data-testid="listing-stepper">
          <div className="flex items-center justify-between mb-2">
            {['Upload', 'Details', 'Analyze', 'Review', 'Post'].map((label, idx) => (
              <div key={idx} className="flex-1 text-center">
                <div className={`w-8 h-8 rounded-full mx-auto flex items-center justify-center text-sm font-semibold ${
                  step > idx + 1 ? 'bg-primary text-white' :
                  step === idx + 1 ? 'bg-primary text-white' :
                  'bg-slate-200 text-slate-500'
                }`}>
                  {step > idx + 1 ? <Check className="w-4 h-4" /> : idx + 1}
                </div>
                <p className="text-xs mt-1 hidden sm:block">{label}</p>
              </div>
            ))}
          </div>
          <Progress value={(step / 5) * 100} className="h-1" />
        </div>

        {/* Step 1: Upload */}
        {step === 1 && (
          <Card className="rounded-2xl border-slate-200/70">
            <CardHeader>
              <CardTitle>Upload Photos</CardTitle>
              <p className="text-sm text-muted-foreground">Take or select 2-6 product photos</p>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center">
                <Upload className="w-12 h-12 mx-auto mb-3 text-muted-foreground" />
                <div className="flex flex-col items-center gap-3">
                  <Button
                    type="button"
                    variant="secondary"
                    onClick={() => cameraInputRef.current?.click()}
                    data-testid="listing-camera-button"
                  >
                    Take Photo
                  </Button>
                  <Label htmlFor="photo-upload" className="cursor-pointer">
                    <span className="text-primary font-semibold">Click to upload</span>
                    <span className="text-muted-foreground"> or drag and drop</span>
                  </Label>
                </div>
                <Input
                  id="photo-upload"
                  data-testid="listing-photo-file-input"
                  type="file"
                  accept="image/*"
                  multiple
                  className="hidden"
                  onChange={handleImageUpload}
                />
                <Input
                  ref={cameraInputRef}
                  type="file"
                  accept="image/*"
                  capture="environment"
                  className="hidden"
                  onChange={handleCameraCapture}
                />
                <p className="text-xs text-muted-foreground mt-2">PNG, JPG up to 10MB (2-6 images)</p>
              </div>

              {images.length > 0 && (
                <div className="grid grid-cols-3 gap-3">
                  {images.map((img, idx) => (
                    <div key={idx} className="relative" data-testid="listing-photo-thumbnail">
                      <img
                        src={URL.createObjectURL(img)}
                        alt={`Product ${idx + 1}`}
                        className="w-full aspect-square object-cover rounded-xl border border-slate-200"
                      />
                      <Button
                        size="sm"
                        variant="destructive"
                        className="absolute top-1 right-1 h-6 w-6 p-0 rounded-full"
                        onClick={() => handleRemoveImage(idx)}
                        data-testid="listing-photo-remove-button"
                      >
                        <X className="w-3 h-3" />
                      </Button>
                      <Badge className="absolute bottom-1 left-1 text-xs">{idx + 1}</Badge>
                    </div>
                  ))}
                </div>
              )}

              <Button
                onClick={handleUploadSubmit}
                disabled={images.length < 2 || images.length > 6}
                className="w-full min-h-11"
              >
                Continue
              </Button>
            </CardContent>
          </Card>
        )}

        {/* Step 2: Details */}
        {step === 2 && (
          <Card className="rounded-2xl border-slate-200/70">
            <CardHeader>
              <CardTitle>Product Details</CardTitle>
              <p className="text-sm text-muted-foreground">Add condition and notes</p>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="condition">Condition</Label>
                <Select value={condition} onValueChange={setCondition}>
                  <SelectTrigger data-testid="listing-condition-select">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {CONDITIONS.map((c) => (
                      <SelectItem key={c.value} value={c.value}>
                        <span>{c.label}</span>
                        {c.desc && <span className="text-muted-foreground text-xs ml-1">— {c.desc}</span>}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div>
                <Label htmlFor="notes">Additional Notes (Optional)</Label>
                <Textarea
                  id="notes"
                  data-testid="listing-notes-textarea"
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="Brand, model, size, defects, etc."
                  rows={4}
                />
              </div>

              <Button
                onClick={handleAnalyze}
                className="w-full min-h-11"
                data-testid="listing-analyze-button"
              >
                Analyze with AI
              </Button>
            </CardContent>
          </Card>
        )}

        {/* Step 3: Processing */}
        {step === 3 && (
          <Card className="rounded-2xl border-slate-200/70" data-testid="analysis-processing-screen">
            <CardContent className="py-12">
              <div className="text-center space-y-6">
                <Loader2 className="w-16 h-16 mx-auto animate-spin text-primary" />
                <div>
                  <h3 className="text-xl font-semibold mb-2">Analyzing Your Product</h3>
                  <p className="text-muted-foreground">{processingStep}</p>
                </div>
                <div className="max-w-sm mx-auto">
                  <Progress value={progress} className="h-2" />
                  <p className="text-sm text-muted-foreground mt-2">{progress}%</p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Step 4: Review */}
        {step === 4 && analysis && (
          <div className="space-y-6">
            <Card className="rounded-2xl border-slate-200/70">
              <CardHeader>
                <CardTitle>Review & Edit</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <Label htmlFor="title">Title</Label>
                  <Input
                    id="title"
                    data-testid="listing-title-input"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    maxLength={80}
                  />
                  <p className="text-xs text-muted-foreground mt-1">{title.length}/80</p>
                </div>

                <div>
                  <Label htmlFor="description">Description</Label>
                  <Textarea
                    id="description"
                    data-testid="listing-description-textarea"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    rows={6}
                  />
                </div>

                <div>
                  <Label htmlFor="price">Price ($)</Label>
                  <Input
                    id="price"
                    data-testid="listing-price-input"
                    type="number"
                    step="0.01"
                    value={price}
                    onChange={(e) => setPrice(parseFloat(e.target.value))}
                  />
                </div>

                <div>
                  <Label>Condition</Label>
                  <div className="mt-1">
                    <Badge variant="outline" className="text-sm px-3 py-1" data-testid="listing-condition-display">
                      {CONDITIONS.find(c => c.value === condition)?.label || condition}
                    </Badge>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Images */}
            <Card className="rounded-2xl border-slate-200/70">
              <CardHeader>
                <CardTitle>Photos</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Original images always shown */}
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                  {(useProcessed && analysis.processed_images?.length > 0
                    ? analysis.processed_images
                    : analysis.original_images
                  ).map((img, idx) => (
                    <img
                      key={idx}
                      src={`${window.location.origin}${img}`}
                      alt={`Product ${idx + 1}`}
                      className="w-full aspect-square object-cover rounded-xl border border-slate-200"
                    />
                  ))}
                </div>

                {/* Background removal option */}
                {!analysis.processed_images?.length ? (
                  <Button
                    variant="outline"
                    onClick={async () => {
                      setRemovingBg(true);
                      try {
                        const response = await axios.post(
                          `${API}/listing/remove-bg/${jobId}`,
                          {},
                          { withCredentials: true }
                        );
                        setAnalysis(prev => ({ ...prev, processed_images: response.data.processed_images }));
                        setUseProcessed(true);
                      } catch (err) {
                        console.error('Background removal failed:', err);
                        alert('Background removal failed. You can still post with original photos.');
                      } finally {
                        setRemovingBg(false);
                      }
                    }}
                    disabled={removingBg}
                    className="w-full"
                    data-testid="remove-bg-button"
                  >
                    {removingBg ? (
                      <>
                        <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                        Removing Backgrounds...
                      </>
                    ) : (
                      'Remove Backgrounds (Optional)'
                    )}
                  </Button>
                ) : (
                  <div className="flex gap-2">
                    <Button
                      variant={useProcessed ? "default" : "outline"}
                      onClick={() => setUseProcessed(true)}
                      className="flex-1"
                      data-testid="results-use-processed-images-toggle"
                    >
                      {useProcessed && <Check className="w-4 h-4 mr-2" />}
                      BG Removed
                    </Button>
                    <Button
                      variant={!useProcessed ? "default" : "outline"}
                      onClick={() => setUseProcessed(false)}
                      className="flex-1"
                    >
                      {!useProcessed && <Check className="w-4 h-4 mr-2" />}
                      Originals
                    </Button>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Pricing */}
            <Card className="rounded-2xl border-slate-200/70">
              <CardHeader>
                <CardTitle>Pricing Research</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-center mb-4">
                  <Badge className="mb-2 bg-amber-500 text-white">Recommended</Badge>
                  <div className="text-3xl font-bold text-slate-900">
                    ${analysis.pricing_data.recommended_price}
                  </div>
                  {analysis.pricing_data.min_price && (
                    <p className="text-sm text-muted-foreground mt-1">
                      Range: ${analysis.pricing_data.min_price} - ${analysis.pricing_data.max_price}
                    </p>
                  )}
                </div>

                {analysis.pricing_data.sample_items && analysis.pricing_data.sample_items.length > 0 && (
                  <div className="mt-4" data-testid="comparable-items-list">
                    <p className="text-sm font-semibold text-slate-700 mb-2">Comparable Listings — verify these are a match:</p>
                    <div className="space-y-2">
                      {analysis.pricing_data.sample_items.map((item, idx) => (
                        <div key={idx} className="flex items-center justify-between p-2 rounded-lg bg-slate-50 border border-slate-200/70 text-sm">
                          <div className="flex-1 min-w-0 mr-2">
                            <p className="truncate text-slate-700">{item.title}</p>
                            <p className="text-xs text-muted-foreground">{item.condition}</p>
                          </div>
                          <div className="flex items-center gap-2 shrink-0">
                            <span className="font-semibold">${item.price}</span>
                            {item.url && (
                              <a
                                href={item.url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-primary hover:text-primary/80 transition-colors"
                                data-testid={`comparable-item-link-${idx}`}
                              >
                                <ExternalLink className="w-4 h-4" />
                              </a>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <div className="mt-4 flex items-start gap-2 p-3 rounded-lg bg-amber-50 border border-amber-200/70" data-testid="shipping-disclaimer">
                  <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                  <p className="text-xs text-amber-800">
                    Recommended price assumes free shipping. Verify your shipping costs before listing to avoid losses. Factor in packaging, weight, and destination when setting your final price.
                  </p>
                </div>
              </CardContent>
            </Card>

            <Button
              onClick={handlePublish}
              disabled={publishing}
              className="w-full min-h-11 text-lg"
            >
              {publishing ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : null}
              Post to eBay
            </Button>
          </div>
        )}

        {/* Step 5: Success */}
        {step === 5 && (
          <Card className="rounded-2xl border-slate-200/70">
            <CardContent className="py-12">
              <div className="text-center space-y-6" data-testid="post-success-message">
                <div className="w-16 h-16 rounded-full bg-green-100 flex items-center justify-center mx-auto">
                  <Check className="w-8 h-8 text-green-600" />
                </div>
                <div>
                  <h3 className="text-2xl font-bold mb-2">Listed on eBay!</h3>
                  <p className="text-muted-foreground">Your product is now live</p>
                </div>
                <div className="space-y-3">
                  <Button
                    variant="outline"
                    onClick={() => window.open(listingUrl, '_blank')}
                    className="w-full"
                    data-testid="ebay-listing-link"
                  >
                    View on eBay
                  </Button>
                  <Button
                    onClick={() => {
                      setStep(1);
                      setImages([]);
                      setJobId(null);
                      setAnalysis(null);
                    }}
                    className="w-full"
                    data-testid="create-another-listing-button"
                  >
                    Create Another Listing
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
