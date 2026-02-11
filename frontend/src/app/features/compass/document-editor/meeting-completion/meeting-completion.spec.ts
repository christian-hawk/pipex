import { ComponentFixture, TestBed } from '@angular/core/testing';

import { MeetingCompletion } from './meeting-completion';

describe('MeetingCompletion', () => {
  let component: MeetingCompletion;
  let fixture: ComponentFixture<MeetingCompletion>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [MeetingCompletion]
    })
    .compileComponents();

    fixture = TestBed.createComponent(MeetingCompletion);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
