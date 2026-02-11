import { Component, Input, Output, EventEmitter, OnInit, OnChanges } from '@angular/core';
import { iSelectOption } from '@app/shared/components/forms/select/select.component';
import { SharedModule } from '@app/shared/shared.module';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';

@Component({
  selector: 'app-vulnerable-status',
  imports: [
		SharedModule,
	],
  templateUrl: './vulnerable-status.html',
  styleUrl: './vulnerable-status.scss',
})
export class VulnerableStatus implements OnInit, OnChanges {
	@Input() collapsed: boolean = true;
	@Input() compass: any;
	public poaStatusOptions: iSelectOption[] = [
		{ label: "Active", value: "active" },
		{ label: "Springing", value: "springing" },
		{ label: "None", value: "none" },
	];
	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();
	
	// Field properties
	trustedContactName: string = '';
	trustedContactRelationship: string = '';
	trustedContactPhone: string = '';
	poaInPlace: boolean = false;
	poaStatus: string = 'none';
	poaOnFileEvexia: boolean = false;
	poaOnFileSchwab: boolean = false;
	comfortSpectrumOnFile: boolean = false;
	inAlignment: boolean = false;
	diminishedCapacity: boolean = false;
	financialExploitation: boolean = false;
	notes: string = '';

	constructor() {
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
	}
	
	ngOnInit() {
		this.initializeFields();
	}
	
	ngOnChanges() {
		this.initializeFields();
	}
	
	private initializeFields(): void {
		if (this.compass?.trusted_contact_name !== undefined) {
			this.trustedContactName = this.compass.trusted_contact_name;
		}
		if (this.compass?.trusted_contact_relationship !== undefined) {
			this.trustedContactRelationship = this.compass.trusted_contact_relationship;
		}
		if (this.compass?.trusted_contact_phone !== undefined) {
			this.trustedContactPhone = this.compass.trusted_contact_phone;
		}
		if (this.compass?.poa_in_place !== undefined) {
			this.poaInPlace = this.compass.poa_in_place;
		}
		if (this.compass?.poa_status !== undefined) {
			this.poaStatus = this.compass.poa_status;
		}
		if (this.compass?.poa_on_file_evexia !== undefined) {
			this.poaOnFileEvexia = this.compass.poa_on_file_evexia;
		}
		if (this.compass?.poa_on_file_schwab !== undefined) {
			this.poaOnFileSchwab = this.compass.poa_on_file_schwab;
		}
		if (this.compass?.comfort_spectrum_on_file !== undefined) {
			this.comfortSpectrumOnFile = this.compass.comfort_spectrum_on_file;
		}
		if (this.compass?.in_alignment !== undefined) {
			this.inAlignment = this.compass.in_alignment;
		}
		if (this.compass?.diminished_capacity !== undefined) {
			this.diminishedCapacity = this.compass.diminished_capacity;
		}
		if (this.compass?.financial_exploitation !== undefined) {
			this.financialExploitation = this.compass.financial_exploitation;
		}
		if (this.compass?.vulnerable_notes !== undefined) {
			this.notes = this.compass.vulnerable_notes;
		}
	}

	 onFieldChange(field: any, value: any) {
		// Update local property and map to backend field names
		switch(field) {
			case 'trustedContactName':
				this.trustedContactName = value;
				field = 'trusted_contact_name';
				break;
			case 'trustedContactRelationship':
				this.trustedContactRelationship = value;
				field = 'trusted_contact_relationship';
				break;
			case 'trustedContactPhone':
				this.trustedContactPhone = value;
				field = 'trusted_contact_phone';
				break;
			case 'poaInPlace':
				this.poaInPlace = value;
				field = 'poa_in_place';
				break;
			case 'poaStatus':
				this.poaStatus = value;
				field = 'poa_status';
				break;
			case 'poaOnFileEvexia':
				this.poaOnFileEvexia = value;
				field = 'poa_on_file_evexia';
				break;
			case 'poaOnFileSchwab':
				this.poaOnFileSchwab = value;
				field = 'poa_on_file_schwab';
				break;
			case 'comfortSpectrumOnFile':
				this.comfortSpectrumOnFile = value;
				field = 'comfort_spectrum_on_file';
				break;
			case 'inAlignment':
				this.inAlignment = value;
				field = 'in_alignment';
				break;
			case 'diminishedCapacity':
				this.diminishedCapacity = value;
				field = 'diminished_capacity';
				break;
			case 'financialExploitation':
				this.financialExploitation = value;
				field = 'financial_exploitation';
				break;
			case 'notes':
				this.notes = value;
				field = 'vulnerable_notes';
				break;
		}
		this.changeSubject.next({ field, value });
	}
}

