import { Component, Input, Output, EventEmitter } from '@angular/core';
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
export class OperationsHousekeeping {
	@Input() collapsed: boolean = true;

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	constructor() {
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
	}

	 onFieldChange(field: any, value: any) {
		this.changeSubject.next({ field, value });
	}
}

