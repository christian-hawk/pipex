import { Component, Input, OnInit, OnChanges, Output, EventEmitter } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { QaNoteItem, QaNoteItemData } from './qa-note-item.component';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';
import { BaseAppComponent } from '@app/shared/components/base-app.component';

@Component({
	selector: 'app-qa-notes',
	imports: [
		SharedModule,
		QaNoteItem,
	],
	templateUrl: './qa-notes.html',
	styleUrl: './qa-notes.scss',
})
export class QaNotes extends BaseAppComponent implements OnInit, OnChanges {
	@Input() collapsed: boolean = true;
	@Input() compass: any;
	public notes: QaNoteItemData[] = [];

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	ngOnInit(): void {
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
		this.initializeFields();
	}

	ngOnChanges(): void {
		this.initializeFields();
	}

	private initializeFields(): void {
		if (this.compass && this.compass.qa_notes) {
			this.notes = this.compass.qa_notes;
		} else if (this.notes.length === 0) {
			// Initialize with one empty note if none exist
			this.addNote();
		}
		this.refresh();
	}

	public addNote() {
		this.notes.push({
			question: '',
			answer: '',
		});
		this.refresh();
    this.onFieldChange('notes', this.notes);
	}

	public removeNote(index: number) {
		this.notes.splice(index, 1);
		this.refresh();
		this.onFieldChange('notes', this.notes);
	}

	public onFieldChange(field: any, value: any) {
		// Update local value and map to snake_case for backend
		switch(field) {
			case 'notes':
				this.notes = value;
				field = 'qa_notes';
				break;
		}
		
		this.changeSubject.next({ field, value });
	}
}
