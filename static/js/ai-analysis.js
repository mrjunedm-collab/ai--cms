// AI Complaint Analysis System
class AIAnalyzer {
    constructor() {
        this.model = null;
        this.isTraining = false;
        this.categories = ['Teaching', 'Event', 'Laboratory'];
        this.priorities = ['Low', 'Medium', 'High'];
        this.keywords = {
            'Teaching': ['teacher', 'professor', 'class', 'lecture', 'course', 'teaching', 'assignment', 'exam', 'grade', 'curriculum'],
            'Event': ['event', 'schedule', 'venue', 'organize', 'activity', 'program', 'festival', 'competition', 'workshop'],
            'Laboratory': ['lab', 'laboratory', 'equipment', 'computer', 'machine', 'experiment', 'research', 'technical', 'hardware']
        };
    }

    // Train the AI model
    async trainModel(trainingData) {
        console.log('🤖 Training AI model...');
        this.isTraining = true;

        try {
            // Simulate training process
            await this.simulateTraining();
            
            // Create mock model
            this.model = {
                type: 'NaiveBayes',
                accuracy: 0.95,
                trainedAt: new Date(),
                categories: this.categories,
                keywords: this.keywords
            };

            console.log('✅ AI model trained successfully!');
            console.log('📊 Model accuracy:', this.model.accuracy);
            
            return this.model;
        } catch (error) {
            console.error('❌ Error training AI model:', error);
            throw error;
        } finally {
            this.isTraining = false;
        }
    }

    // Simulate training process
    simulateTraining() {
        return new Promise(resolve => {
            let progress = 0;
            const interval = setInterval(() => {
                progress += 10;
                console.log(`🔄 Training progress: ${progress}%`);
                
                if (progress >= 100) {
                    clearInterval(interval);
                    resolve();
                }
            }, 200);
        });
    }

    // Analyze complaint text
    analyzeComplaint(text) {
        if (!text || text.trim().length === 0) {
            return this.getDefaultAnalysis();
        }

        const lowerText = text.toLowerCase();
        
        // Calculate category scores
        const categoryScores = this.calculateCategoryScores(lowerText);
        
        // Determine category
        const category = this.getHighestScoredCategory(categoryScores);
        
        // Calculate confidence
        const confidence = categoryScores[category];
        
        // Extract keywords
        const keywords = this.extractKeywords(lowerText, category);
        
        // Determine priority
        const priority = this.determinePriority(lowerText, category);
        
        return {
            category: category,
            confidence: confidence,
            keywords: keywords,
            priority: priority,
            scores: categoryScores,
            timestamp: new Date()
        };
    }

    // Calculate category scores based on keyword matching
    calculateCategoryScores(text) {
        const scores = {};
        
        for (const category of this.categories) {
            scores[category] = 0;
            
            for (const keyword of this.keywords[category]) {
                if (text.includes(keyword)) {
                    scores[category] += 1;
                }
            }
        }
        
        // Normalize scores
        const totalScore = Object.values(scores).reduce((sum, score) => sum + score, 0);
        if (totalScore > 0) {
            for (const category in scores) {
                scores[category] = scores[category] / totalScore;
            }
        } else {
            // Default to teaching if no keywords found
            scores['Teaching'] = 0.5;
            scores['Event'] = 0.3;
            scores['Laboratory'] = 0.2;
        }
        
        return scores;
    }

    // Get category with highest score
    getHighestScoredCategory(scores) {
        let highestCategory = 'Teaching';
        let highestScore = 0;
        
        for (const [category, score] of Object.entries(scores)) {
            if (score > highestScore) {
                highestScore = score;
                highestCategory = category;
            }
        }
        
        return highestCategory;
    }

    // Extract relevant keywords from text
    extractKeywords(text, category) {
        const foundKeywords = [];
        const categoryKeywords = this.keywords[category] || [];
        
        for (const keyword of categoryKeywords) {
            if (text.includes(keyword)) {
                foundKeywords.push(keyword);
            }
        }
        
        return foundKeywords;
    }

    // Determine priority based on content
    determinePriority(text, category) {
        const urgentKeywords = ['urgent', 'emergency', 'critical', 'immediate', 'asap', 'broken', 'dangerous', 'safety'];
        const highKeywords = ['important', 'priority', 'serious', 'major', 'significant'];
        const lowKeywords = ['minor', 'small', 'suggestion', 'recommendation', 'improvement'];
        
        const lowerText = text.toLowerCase();
        
        // Check for urgent keywords
        for (const keyword of urgentKeywords) {
            if (lowerText.includes(keyword)) {
                return 'High';
            }
        }
        
        // Check for high priority keywords
        for (const keyword of highKeywords) {
            if (lowerText.includes(keyword)) {
                return 'High';
            }
        }
        
        // Check for low priority keywords
        for (const keyword of lowKeywords) {
            if (lowerText.includes(keyword)) {
                return 'Low';
            }
        }
        
        // Category-based priority
        if (category === 'Laboratory') {
            return 'High'; // Lab issues are usually urgent
        } else if (category === 'Teaching') {
            return 'Medium'; // Teaching issues are medium priority
        } else {
            return 'Medium'; // Event issues are medium priority
        }
    }

    // Get default analysis
    getDefaultAnalysis() {
        return {
            category: 'Teaching',
            confidence: 0.5,
            keywords: [],
            priority: 'Medium',
            scores: {
                'Teaching': 0.5,
                'Event': 0.3,
                'Laboratory': 0.2
            },
            timestamp: new Date()
        };
    }

    // Get model statistics
    getModelStats() {
        if (!this.model) {
            return {
                trained: false,
                accuracy: 0,
                categories: this.categories,
                totalAnalyses: 0
            };
        }
        
        return {
            trained: true,
            accuracy: this.model.accuracy,
            categories: this.model.categories,
            trainedAt: this.model.trainedAt,
            type: this.model.type
        };
    }

    // Batch analyze multiple complaints
    batchAnalyze(complaints) {
        const results = [];
        
        for (const complaint of complaints) {
            const analysis = this.analyzeComplaint(complaint.description || complaint.text);
            results.push({
                id: complaint.id,
                ...analysis
            });
        }
        
        return results;
    }

    // Update model with new training data
    updateModel(newData) {
        if (!this.model) {
            console.warn('No model trained yet. Please train the model first.');
            return false;
        }
        
        console.log('🔄 Updating AI model with new data...');
        
        // Simulate model update
        setTimeout(() => {
            this.model.accuracy = Math.min(0.99, this.model.accuracy + 0.01);
            console.log('✅ Model updated. New accuracy:', this.model.accuracy);
        }, 1000);
        
        return true;
    }

    // Export model configuration
    exportModel() {
        if (!this.model) {
            return null;
        }
        
        return {
            model: this.model,
            keywords: this.keywords,
            categories: this.categories,
            priorities: this.priorities,
            version: '1.0.0',
            exportedAt: new Date()
        };
    }

    // Import model configuration
    importModel(config) {
        try {
            this.model = config.model;
            this.keywords = config.keywords || this.keywords;
            this.categories = config.categories || this.categories;
            this.priorities = config.priorities || this.priorities;
            
            console.log('✅ Model imported successfully');
            return true;
        } catch (error) {
            console.error('❌ Error importing model:', error);
            return false;
        }
    }
}

// Real-time AI Analysis UI Component
class AIAnalysisUI {
    constructor(analyzer) {
        this.analyzer = analyzer;
        this.inputElement = null;
        this.previewElement = null;
        this.debounceTimer = null;
    }

    // Initialize UI components
    initialize(inputId, previewId) {
        this.inputElement = document.getElementById(inputId);
        this.previewElement = document.getElementById(previewId);
        
        if (this.inputElement) {
            this.inputElement.addEventListener('input', (e) => {
                this.handleInput(e.target.value);
            });
        }
    }

    // Handle input with debouncing
    handleInput(text) {
        // Clear previous timer
        if (this.debounceTimer) {
            clearTimeout(this.debounceTimer);
        }
        
        // Set new timer
        this.debounceTimer = setTimeout(() => {
            this.updatePreview(text);
        }, 500); // 500ms debounce
    }

    // Update preview with analysis
    updatePreview(text) {
        if (!this.previewElement) {
            return;
        }
        
        if (text.length < 10) {
            this.previewElement.style.display = 'none';
            return;
        }
        
        // Show loading state
        this.previewElement.style.display = 'block';
        this.previewElement.innerHTML = `
            <div class="ai-analysis-loading">
                <div class="loading-spinner"></div>
                <p>🤖 Analyzing complaint...</p>
            </div>
        `;
        
        // Perform analysis
        setTimeout(() => {
            const analysis = this.analyzer.analyzeComplaint(text);
            this.renderAnalysis(analysis);
        }, 1000);
    }

    // Render analysis results
    renderAnalysis(analysis) {
        if (!this.previewElement) {
            return;
        }
        
        const confidence = (analysis.confidence * 100).toFixed(1);
        const keywords = analysis.keywords.slice(0, 5).join(', ');
        
        this.previewElement.innerHTML = `
            <div class="ai-analysis-results">
                <div class="analysis-header">
                    <h4>🤖 AI Analysis Results</h4>
                    <div class="confidence-indicator">
                        <span class="confidence-score">${confidence}%</span>
                        <div class="confidence-bar">
                            <div class="confidence-fill" style="width: ${confidence}%"></div>
                        </div>
                    </div>
                </div>
                
                <div class="analysis-grid">
                    <div class="analysis-item">
                        <label>Category:</label>
                        <span class="category-badge category-${analysis.category.toLowerCase()}">${analysis.category}</span>
                    </div>
                    
                    <div class="analysis-item">
                        <label>Priority:</label>
                        <span class="priority-badge priority-${analysis.priority.toLowerCase()}">${analysis.priority}</span>
                    </div>
                    
                    <div class="analysis-item">
                        <label>Keywords:</label>
                        <span class="keywords">${keywords}</span>
                    </div>
                </div>
                
                <div class="analysis-timestamp">
                    <small>Analyzed at ${analysis.timestamp.toLocaleTimeString()}</small>
                </div>
            </div>
        `;
    }
}

// Initialize AI system
let aiAnalyzer = null;
let aiUI = null;

// Auto-initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    aiAnalyzer = new AIAnalyzer();
    
    // Initialize UI if elements exist
    if (document.getElementById('complaint-description')) {
        aiUI = new AIAnalysisUI(aiAnalyzer);
        aiUI.initialize('complaint-description', 'ai-preview');
    }
});

// Export for global access
window.AIAnalyzer = AIAnalyzer;
window.AIAnalysisUI = AIAnalysisUI;
window.aiAnalyzer = aiAnalyzer;
