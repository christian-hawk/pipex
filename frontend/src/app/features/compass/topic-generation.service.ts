import { Injectable } from '@angular/core';
import { firstValueFrom, Observable, BehaviorSubject } from 'rxjs';
import { HttpClient } from '@angular/common/http';
import { BaseApi } from '@services/api/base.api';

export interface TopicGenerateRequest {
  execution_id?: string;
  client_data?: any;
  calculations?: any;
  num_topics?: number;
  departments?: string[];
  ai_provider?: string;
  meeting_context?: any;
}

export interface GeneratedTopic {
  topic_id: string;
  order_index: number;
  department: string;
  title: string;
  description: string;
  talking_points: string[];
  compliance_checks: string[];
  priority: string;
  estimated_duration: number;
  notes?: string;
  action_items: string[];
  relevant_documents: string[];
  data_points: any;
  generated_at: string;
  // UI specific fields
  hideContent?: boolean;
  checked?: boolean;
  live_notes?: string;
}

export interface TopicGenerateResponse {
  topics: GeneratedTopic[];
  total_topics: number;
  estimated_meeting_duration: number;
  compliance_checklist: string[];
  generation_method: string;
  generated_at: string;
}

export interface TopicDepartment {
  value: string;
  name: string;
  description: string;
}

export interface TopicPriority {
  value: string;
  name: string;
  description: string;
}

@Injectable()
export class TopicGenerationService extends BaseApi {
  private topicsSubject = new BehaviorSubject<GeneratedTopic[]>([]);
  public topics$ = this.topicsSubject.asObservable();
  
  private generatingSubject = new BehaviorSubject<boolean>(false);
  public generating$ = this.generatingSubject.asObservable();

  /**
   * Generate AI-powered meeting topics
   */
  async generateTopics(request: TopicGenerateRequest): Promise<TopicGenerateResponse> {
    this.generatingSubject.next(true);
    
    try {
      const response = await firstValueFrom(
        this.post(this.url('topics/generate'), request) as Observable<TopicGenerateResponse>
      );
      
      // Update the topics subject with new topics
      this.topicsSubject.next(response.topics);
      
      return response;
    } finally {
      this.generatingSubject.next(false);
    }
  }

  /**
   * Generate topics from Step Functions execution
   */
  async generateTopicsFromExecution(
    executionId: string, 
    numTopics: number = 5,
    departments?: string[]
  ): Promise<TopicGenerateResponse> {
    return this.generateTopics({
      execution_id: executionId,
      num_topics: numTopics,
      departments: departments,
      ai_provider: 'template' // Default to template for now
    });
  }

  /**
   * Generate topics with specific client data
   */
  async generateTopicsForClient(
    clientData: any,
    calculations: any,
    numTopics: number = 5
  ): Promise<TopicGenerateResponse> {
    return this.generateTopics({
      client_data: clientData,
      calculations: calculations,
      num_topics: numTopics,
      ai_provider: 'template'
    });
  }

  /**
   * Get a specific topic by ID
   */
  getTopic(topicId: string): Observable<GeneratedTopic> {
    return this.get(this.url('topics/:topicId').params({ topicId })) as Observable<GeneratedTopic>;
  }

  /**
   * Update a topic
   */
  async updateTopic(topicId: string, updates: Partial<GeneratedTopic>): Promise<any> {
    const response = await firstValueFrom(
      this.put(this.url('topics/:topicId').params({ topicId }), updates)
    );
    
    // Update local topics
    const topics = this.topicsSubject.value;
    const index = topics.findIndex(t => t.topic_id === topicId);
    if (index !== -1) {
      topics[index] = { ...topics[index], ...updates };
      this.topicsSubject.next([...topics]);
    }
    
    return response;
  }

  /**
   * Delete a topic
   */
  async deleteTopic(topicId: string): Promise<void> {
    await firstValueFrom(
      this.del(this.url('topics/:topicId').params({ topicId }))
    );
    
    // Remove from local topics
    const topics = this.topicsSubject.value.filter(t => t.topic_id !== topicId);
    this.topicsSubject.next(topics);
  }

  /**
   * Get available departments
   */
  getDepartments(): Observable<{ departments: TopicDepartment[] }> {
    return this.get(this.url('topics/departments/list'));
  }

  /**
   * Get priority levels
   */
  getPriorities(): Observable<{ priorities: TopicPriority[] }> {
    return this.get(this.url('topics/priorities/list'));
  }

  /**
   * Get department templates
   */
  getDepartmentTemplates(department: string): Observable<any> {
    return this.get(this.url('topics/templates/department/:department').params({ department }));
  }

  /**
   * Bulk generate topics for multiple clients
   */
  async bulkGenerateTopics(
    clientIds: string[],
    numTopicsPerClient: number = 5
  ): Promise<any> {
    return firstValueFrom(
      this.post(this.url('topics/bulk-generate'), {
        client_ids: clientIds,
        num_topics_per_client: numTopicsPerClient,
        ai_provider: 'template'
      })
    );
  }

  /**
   * Convert generated topics to UI format
   */
  convertToUIFormat(topics: GeneratedTopic[]): any[] {
    return topics.map(topic => ({
      type: this.mapDepartmentToType(topic.department),
      title: topic.title,
      notes: topic.description,
      live_notes: '',
      checks: topic.compliance_checks,
      talking_points: topic.talking_points,
      action_items: topic.action_items,
      priority: topic.priority,
      duration: topic.estimated_duration,
      hideContent: false,
      checked: false,
      generated: true,
      topic_id: topic.topic_id,
      data_points: topic.data_points
    }));
  }

  /**
   * Map department to UI type
   */
  private mapDepartmentToType(department: string): string {
    const mapping: { [key: string]: string } = {
      'growth': 'growth',
      'income': 'income',
      'estate': 'estate',
      'tax': 'tax',
      'risk': 'other',
      'philanthropy': 'other',
      'business': 'other',
      'family': 'other'
    };
    
    return mapping[department] || 'other';
  }

  /**
   * Get current topics
   */
  getCurrentTopics(): GeneratedTopic[] {
    return this.topicsSubject.value;
  }

  /**
   * Clear topics
   */
  clearTopics(): void {
    this.topicsSubject.next([]);
  }

  /**
   * Add manual topic
   */
  addManualTopic(topic: Partial<GeneratedTopic>): void {
    const newTopic: GeneratedTopic = {
      topic_id: `manual-${Date.now()}`,
      order_index: this.topicsSubject.value.length + 1,
      department: topic.department || 'general',
      title: topic.title || 'New Topic',
      description: topic.description || '',
      talking_points: topic.talking_points || [],
      compliance_checks: topic.compliance_checks || [],
      priority: topic.priority || 'medium',
      estimated_duration: topic.estimated_duration || 15,
      action_items: topic.action_items || [],
      relevant_documents: topic.relevant_documents || [],
      data_points: topic.data_points || {},
      generated_at: new Date().toISOString(),
      notes: topic.notes
    };
    
    const topics = [...this.topicsSubject.value, newTopic];
    this.topicsSubject.next(topics);
  }

  /**
   * Reorder topics
   */
  reorderTopics(fromIndex: number, toIndex: number): void {
    const topics = [...this.topicsSubject.value];
    const [removed] = topics.splice(fromIndex, 1);
    topics.splice(toIndex, 0, removed);
    
    // Update order indices
    topics.forEach((topic, index) => {
      topic.order_index = index + 1;
    });
    
    this.topicsSubject.next(topics);
  }

  /**
   * Get total estimated duration
   */
  getTotalDuration(): number {
    return this.topicsSubject.value.reduce(
      (total, topic) => total + (topic.estimated_duration || 15), 
      0
    );
  }

  /**
   * Get compliance checklist
   */
  getComplianceChecklist(): string[] {
    const checks = new Set<string>();
    
    this.topicsSubject.value.forEach(topic => {
      topic.compliance_checks?.forEach(check => checks.add(check));
    });
    
    // Add standard checks
    checks.add('Client identity verification completed');
    checks.add('Meeting notes documented');
    checks.add('Risk tolerance review conducted');
    checks.add('Investment objectives confirmed');
    
    return Array.from(checks);
  }
}