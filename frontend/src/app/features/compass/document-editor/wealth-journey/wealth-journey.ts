import { Component, Input, Output, EventEmitter, OnInit, OnChanges } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';

@Component({
  selector: 'app-wealth-journey',
  imports: [
		SharedModule,
	],
  templateUrl: './wealth-journey.html',
  styleUrl: './wealth-journey.scss',
})
export class WealthJourney implements OnInit, OnChanges {
	@Input() collapsed: boolean = true;
	@Input() compass: any;
	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	// Field properties
	public currentStep: string = '';
	public nextMeetingType: string = '';
	public totalFocusMeetings: string = '';
	public anniversaryDate: string = '';

	constructor() {
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
	}

	ngOnInit(): void {
		this.initializeFields();
	}

	ngOnChanges(): void {
		this.initializeFields();
	}

	private initializeFields(): void {
		if (this.compass) {
			this.currentStep = this.compass.current_step || '';
			this.nextMeetingType = this.compass.next_meeting_type || '';
			this.totalFocusMeetings = this.compass.total_focus_meetings || '';
			this.anniversaryDate = this.compass.anniversary_date || '';
		}
	}

	onFieldChange(field: any, value: any) {
		// Update local value and map to snake_case for backend
		switch(field) {
			case 'currentStep':
				this.currentStep = value;
				field = 'current_step';
				break;
			case 'nextMeetingType':
				this.nextMeetingType = value;
				field = 'next_meeting_type';
				break;
			case 'totalFocusMeetings':
				this.totalFocusMeetings = value;
				field = 'total_focus_meetings';
				break;
			case 'anniversaryDate':
				this.anniversaryDate = value;
				field = 'anniversary_date';
				break;
		}
		
		this.changeSubject.next({ field, value });
	}
}

