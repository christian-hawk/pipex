import { Component, Input, Output, EventEmitter, OnInit, OnChanges } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';
import { iCompassEstate } from '../../compass.interface';

@Component({
  selector: 'app-estate-info',
  imports: [
		SharedModule,
	],
  templateUrl: './estate-info.html',
  styleUrl: './estate-info.scss',
})
export class EstateInfo extends BaseAppComponent implements OnInit, OnChanges {
	@Input() collapsed: boolean = true;
  @Input() compass: any;
  @Output() onChange = new EventEmitter<any>();
  private changeSubject = new Subject<any>();
  
  // Field properties
  planInPlace: boolean = false;
  doneThroughEvexia: boolean = false;
  documentsOnFile: boolean = false;
  beneficiaryReviewDate: string = '';
  notes: string = '';

  constructor() {
    super();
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
    if (this.compass?.estate_plan_in_place !== undefined) {
      this.planInPlace = this.compass.estate_plan_in_place;
    }
    if (this.compass?.estate_done_through_evexia !== undefined) {
      this.doneThroughEvexia = this.compass.estate_done_through_evexia;
    }
    if (this.compass?.estate_documents_on_file !== undefined) {
      this.documentsOnFile = this.compass.estate_documents_on_file;
    }
    if (this.compass?.beneficiary_review_date !== undefined) {
      this.beneficiaryReviewDate = this.compass.beneficiary_review_date;
    }
    if (this.compass?.estate_notes !== undefined) {
      this.notes = this.compass.estate_notes;
    }
  }

  onFieldChange(field: any, value: any) {
    // Update local property
    switch(field) {
      case 'planInPlace':
        this.planInPlace = value;
        field = 'estate_plan_in_place';
        break;
      case 'doneThroughEvexia':
        this.doneThroughEvexia = value;
        field = 'estate_done_through_evexia';
        break;
      case 'documentsOnFile':
        this.documentsOnFile = value;
        field = 'estate_documents_on_file';
        break;
      case 'beneficiaryReviewDate':
        this.beneficiaryReviewDate = value;
        field = 'beneficiary_review_date';
        break;
      case 'notes':
        this.notes = value;
        field = 'estate_notes';
        break;
    }
    this.changeSubject.next({ field, value });
  }
}
