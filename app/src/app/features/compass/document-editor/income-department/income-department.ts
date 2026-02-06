import { Component, Input, Output, EventEmitter } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { ComfortSpectrumLevel } from '../comfort-spectrum-level/comfort-spectrum-level';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';
import { iCompassIncome } from '../../compass.interface';

@Component({
	selector: 'app-income-department',
	imports: [
		SharedModule,
		ComfortSpectrumLevel,
	],
	templateUrl: './income-department.html',
	styleUrl: './income-department.scss',
})
export class IncomeDepartment {
	@Input() collapsed: boolean = true;
	@Input({ required: true }) income!: iCompassIncome;

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	constructor() {
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
	}

	onFieldChange(field: string, value: any) {
		console.log("submitting ", field);
		this.changeSubject.next({ field, value });
	}
}
