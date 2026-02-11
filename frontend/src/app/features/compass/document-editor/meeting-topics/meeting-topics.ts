import { ChangeDetectionStrategy, Component, Input, OnInit, OnChanges, Output, EventEmitter } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { MeetingTopicData, MeetingTopicsItem } from './meeting-topic-item.component';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { TableModule } from "primeng/table";
import { TopicGenerationService, GeneratedTopic } from '../../topic-generation.service';
import { Toaster } from '@app/services/toaster/toaster.service';
import { ButtonModule } from 'primeng/button';
import { ProgressSpinnerModule } from 'primeng/progressspinner';

@Component({
	selector: 'app-meeting-topics',
	imports: [
    SharedModule,
    MeetingTopicsItem,
    TableModule,
    ButtonModule,
    ProgressSpinnerModule
],
	templateUrl: './meeting-topics.html',
	styleUrl: './meeting-topics.scss',
	changeDetection: ChangeDetectionStrategy.Default,
})
export class MeetingTopics extends BaseAppComponent implements OnInit, OnChanges {
	@Input() collapsed: boolean = true;
	@Input() compass: any;
	@Input() clientData?: any;
	@Input() calculations?: any;
	public topics: any[] = [];
	public isGenerating: boolean = false;
	public generatedTopics: GeneratedTopic[] = [];

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	constructor(
		private topicService: TopicGenerationService,
		private toaster: Toaster
	) {
		super();
	}

	ngOnInit(): void {
		// Subscribe to generated topics
		this.topicService.topics$.subscribe(topics => {
			if (topics.length > 0) {
				this.generatedTopics = topics;
				this.applyGeneratedTopics(topics);
			}
		});
		
		// Subscribe to generation status
		this.topicService.generating$.subscribe(generating => {
			this.isGenerating = generating;
		});
		
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
		
		this.initializeFields();
	}

	ngOnChanges(): void {
		this.initializeFields();
	}

	private initializeFields(): void {
		if (this.compass && this.compass.meeting_topics) {
			this.topics = this.compass.meeting_topics;
		} else {
			// Initialize with default topics
			this.topics = [
				{ type: "growth", hideContent: false },
				{ type: "income", hideContent: true },
				{ type: "estate", hideContent: true },
				{ type: "tax", hideContent: true },
			];
		}
	}

	public addTopic(): void {
		this.topics.push({ type: "other", hideContent: false });
    this.onFieldChange('topics', this.topics);
	}
	public removeTopic(index: number) {
		console.log("removing ", index);
		this.topics.splice(index, 1);
		console.log(this.topics);
		this.refresh();
    this.onFieldChange('topics', this.topics);
	}

	public onFieldChange(field: any, value: any) {
		// Update local value and map to snake_case for backend
		switch(field) {
			case 'topics':
				this.topics = value;
				field = 'meeting_topics';
				break;
		}
		
		this.changeSubject.next({ field, value });
	}
	
	public async generateTopics(): Promise<void> {
		try {
			const departments = this.topics
				.filter(t => t.type !== 'other')
				.map(t => t.type);
			
			const response = await this.topicService.generateTopics({
				client_data: this.clientData,
				calculations: this.calculations,
				num_topics: 5,
				departments: departments.length > 0 ? departments : ['growth', 'income', 'estate', 'tax'],
				ai_provider: 'template'
			});
			
			this.toaster.success(`Generated ${response.total_topics} topics successfully`);
		} catch (error) {
			this.toaster.error('Failed to generate topics');
			console.error('Topic generation error:', error);
		}
	}
	
	private applyGeneratedTopics(generatedTopics: GeneratedTopic[]): void {
		// Convert generated topics to UI format
		const uiTopics = this.topicService.convertToUIFormat(generatedTopics);
		
		// Replace existing topics with generated ones
		this.topics = uiTopics;
		this.onFieldChange('topics', this.topics);
		this.refresh();
	}
	
	public clearGeneratedTopics(): void {
		this.topicService.clearTopics();
		this.generatedTopics = [];
		// Reset to default topics
		this.topics = [
			{ type: "growth", hideContent: false },
			{ type: "income", hideContent: true },
			{ type: "estate", hideContent: true },
			{ type: "tax", hideContent: true },
		];
		this.onFieldChange('topics', this.topics);
	}
	
	public getTopicIcon(type: string): string {
		const icons: {[key: string]: string} = {
			'growth': 'fa-chart-line',
			'income': 'fa-dollar-sign',
			'estate': 'fa-home',
			'tax': 'fa-calculator',
			'other': 'fa-comment'
		};
		return icons[type] || 'fa-comment';
	}
	
	public getTopicColor(priority: string): string {
		const colors: {[key: string]: string} = {
			'critical': 'danger',
			'high': 'warning',
			'medium': 'info',
			'low': 'secondary'
		};
		return colors[priority] || 'secondary';
	}
}

