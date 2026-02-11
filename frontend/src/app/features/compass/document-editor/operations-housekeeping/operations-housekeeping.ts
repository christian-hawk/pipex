import { Component, Input, Output, EventEmitter, OnInit, OnChanges } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';

@Component({
	selector: 'app-operations-housekeeping',
	imports: [
		SharedModule,
	],
	templateUrl: './operations-housekeeping.html',
	styleUrl: './operations-housekeeping.scss',
})
export class OperationsHousekeeping implements OnInit, OnChanges {
	@Input() collapsed: boolean = true;
	@Input() compass: any;

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	// Field properties
	public adminNotes: string = '';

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
			this.adminNotes = this.compass.admin_notes || '';
		}
	}

	onFieldChange(field: any, value: any) {
		// Update local value and map to snake_case for backend
		switch(field) {
			case 'adminNotes':
				this.adminNotes = value;
				field = 'admin_notes';
				break;
		}
		
		this.changeSubject.next({ field, value });
	}
}

