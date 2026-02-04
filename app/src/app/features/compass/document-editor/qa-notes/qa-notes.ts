import { Component, Input, OnInit, Output, EventEmitter } from '@angular/core';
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
export class QaNotes extends BaseAppComponent implements OnInit {
	@Input() collapsed: boolean = true;
	public notes: QaNoteItemData[] = [];

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	ngOnInit(): void {
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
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
		this.changeSubject.next({ field, value });
	}
}
