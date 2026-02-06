import { Component, Input, Output, EventEmitter } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';
import { iCompass } from '../../compass.interface';

@Component({
	selector: 'app-tax-info',
	imports: [
		SharedModule,
	],
	templateUrl: './tax-info.html',
	styleUrl: './tax-info.scss',
})
export class TaxInfo {
	@Input() collapsed: boolean = true;
	@Input({ required: true }) compass!: iCompass;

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

