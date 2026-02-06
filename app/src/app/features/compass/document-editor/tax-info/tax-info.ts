import { Component, Input, Output, EventEmitter, OnInit, OnChanges } from '@angular/core';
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
export class TaxInfo implements OnInit, OnChanges {
	@Input() collapsed: boolean = true;
	@Input() compass: any;

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	// Field properties
	public evexiaAccountingClient: boolean = false;
	public permissionToShare: boolean = false;
	public permissionGivenDate: string = '';
	public taxSensitiveUdf: boolean = false;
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
			this.evexiaAccountingClient = this.compass.evexia_accounting_client || false;
			this.permissionToShare = this.compass.permission_to_share || false;
			this.permissionGivenDate = this.compass.permission_given_date || '';
			this.taxSensitiveUdf = this.compass.tax_sensitive_udf || false;
			this.notes = this.compass.tax_notes || '';
		}
	}

	onFieldChange(field: any, value: any) {
		// Update local value
		switch(field) {
			case 'evexiaAccountingClient':
				this.evexiaAccountingClient = value;
				field = 'evexia_accounting_client';
				break;
			case 'permissionToShare':
				this.permissionToShare = value;
				field = 'permission_to_share';
				break;
			case 'permissionGivenDate':
				this.permissionGivenDate = value;
				field = 'permission_given_date';
				break;
			case 'taxSensitiveUdf':
				this.taxSensitiveUdf = value;
				field = 'tax_sensitive_udf';
				break;
			case 'notes':
				this.notes = value;
				field = 'tax_notes';
				break;
		}
		
		this.changeSubject.next({ field, value });
	}
}

