import { Component, Input, Output, EventEmitter, OnInit, OnChanges } from '@angular/core';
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
export class IncomeDepartment implements OnInit, OnChanges {
	@Input() collapsed: boolean = true;
	@Input() compass: any;

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	// Field values
	public lastDiscussed: string = '';
	public currentIncomeYears: number | null = null;
	public desiredIncomeYears: number | null = null;
	public comfortSpectrum: string = '';
	public explanation: string = '';
	public notes: string = '';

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
			// Check for any saved field to determine if we should use saved data
			const hasSavedData = this.compass.comfort_spectrum !== undefined || 
				this.compass.explanation !== undefined || 
				this.compass.notes !== undefined ||
				this.compass.lastDiscussed !== undefined ||
				this.compass.currentIncomeYears !== undefined;
			
			if (hasSavedData) {
				// Load saved values
				this.lastDiscussed = this.compass.lastDiscussed || '';
				this.currentIncomeYears = this.compass.currentIncomeYears || null;
				this.desiredIncomeYears = this.compass.desiredIncomeYears || null;
				this.comfortSpectrum = this.compass.comfort_spectrum || '';
				this.explanation = this.compass.explanation || '';
				this.notes = this.compass.notes || '';
				console.log('IncomeDepartment initialized from saved fields:', {
					comfortSpectrum: this.comfortSpectrum,
					explanation: this.explanation,
					notes: this.notes,
					lastDiscussed: this.lastDiscussed
				});
			}
		}
	}

	onFieldChange(field: string, value: any) {
		console.log("submitting ", field);
		
		// Update local value
		switch(field) {
			case 'lastDiscussed':
				this.lastDiscussed = value;
				break;
			case 'currentIncomeYears':
				this.currentIncomeYears = value;
				break;
			case 'desiredIncomeYears':
				this.desiredIncomeYears = value;
				break;
			case 'comfort_spectrum':
				this.comfortSpectrum = value;
				break;
			case 'explanation':
				this.explanation = value;
				break;
			case 'notes':
				this.notes = value;
				break;
		}
		
		this.changeSubject.next({ field, value });
	}
}
