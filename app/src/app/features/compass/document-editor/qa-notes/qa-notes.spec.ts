import { ComponentFixture, TestBed } from '@angular/core/testing';

import { QaNotes } from './qa-notes';

describe('QaNotes', () => {
  let component: QaNotes;
  let fixture: ComponentFixture<QaNotes>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [QaNotes]
    })
    .compileComponents();

    fixture = TestBed.createComponent(QaNotes);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
