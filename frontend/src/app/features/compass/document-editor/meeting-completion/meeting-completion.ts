import { Component, Input, Output, EventEmitter, OnInit, OnChanges } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';

@Component({
	selector: 'app-meeting-completion',
	imports: [
		SharedModule,
	],
	templateUrl: './meeting-completion.html',
	styleUrl: './meeting-completion.scss',
})
export class MeetingCompletion extends BaseAppComponent implements OnInit, OnChanges {
	@Input() collapsed: boolean = true;
	@Input() compass: any;

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	// Field properties
	public recapEmailed: boolean = false;
	public initials: string = '';
	public dateCompleted: string = '';

	constructor() {
		super();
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
			this.recapEmailed = this.compass.recap_emailed || false;
			this.initials = this.compass.initials || '';
			this.dateCompleted = this.compass.date_completed || '';
		}
	}

	onFieldChange(field: any, value: any) {
		// Update local value and map to snake_case for backend
		switch(field) {
			case 'recapEmailed':
				this.recapEmailed = value;
				field = 'recap_emailed';
				break;
			case 'initials':
				this.initials = value;
				break;
			case 'dateCompleted':
				this.dateCompleted = value;
				field = 'date_completed';
				break;
		}
		
		this.changeSubject.next({ field, value });
	}
}

