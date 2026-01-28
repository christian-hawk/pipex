import { Component, Input, OnInit } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { QaNoteItem, QaNoteItemData } from './qa-note-item.component';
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

	ngOnInit(): void {
	}

	public addNote() {
		this.notes.push({
			question: '',
			answer: '',
		});
		this.refresh();
	}

	public removeNote(index: number) {
		this.notes.splice(index, 1);
		this.refresh();
	}

}
